"""Direct actual native co_reply_intention test on disposable copies of a
previously authenticated delivered fallback. Mutations intentionally bypass
the enclosing fingerprint, isolating defense-in-depth, not a host bypass."""
import argparse, hashlib, json, pathlib, shutil, sqlite3, subprocess
p=argparse.ArgumentParser()
p.add_argument('--db',type=pathlib.Path,required=True);p.add_argument('--old',type=pathlib.Path,required=True);p.add_argument('--new',type=pathlib.Path,required=True);p.add_argument('--headers',type=pathlib.Path,required=True);p.add_argument('--donor',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
a.out.mkdir()
PREFIX=r'''
#include <sqlite3.h>
#include <openssl/sha.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <stdint.h>
#include <assert.h>
static const char hearing_prefix[]="I see my words appear in the conversation: \xe2\x80\x9c";
static const char hearing_end[]="\xe2\x80\x9d";
typedef struct {char digest[65];int64_t tick,neural_tick;} min_receipt;
#define TEXT(i,v) (sqlite3_bind_text(q,(i),(v),-1,SQLITE_TRANSIENT)==SQLITE_OK)
#define INT(i,v) (sqlite3_bind_int64(q,(i),(sqlite3_int64)(v))==SQLITE_OK)
static const char *col_text(sqlite3_stmt *q,int n){return (const char*)sqlite3_column_text(q,n);}
static int eq(sqlite3_stmt *q,int n,const char *v){const char *s=col_text(q,n);return s&&v&&!strcmp(s,v);}
static void hex_digest(const unsigned char *s,size_t n,char out[65]){unsigned char h[32];size_t i;SHA256(s,n,h);for(i=0;i<32;i++)sprintf(out+i*2,"%02x",h[i]);}
'''
SUFFIX=r'''
int main(int argc,char **argv){
 sqlite3 *db=NULL;min_receipt r;sqlite3_stmt *q=NULL;int state,ok;
 assert(argc==8);assert(sqlite3_open(argv[1],&db)==SQLITE_OK);
 assert(strlen(argv[4])==64);memcpy(r.digest,argv[4],65);r.tick=atoll(argv[5]);r.neural_tick=0;state=atoi(argv[6]);
 assert(sqlite3_exec(db,"CREATE TEMP TABLE rt10_memory_owned(id TEXT PRIMARY KEY);BEGIN",NULL,NULL,NULL)==SQLITE_OK);
 if(argv[7][0]){
  assert(sqlite3_prepare_v2(db,"INSERT INTO temp.rt10_memory_owned VALUES(?1)",-1,&q,NULL)==SQLITE_OK);
  assert(TEXT(1,argv[7])&&sqlite3_step(q)==SQLITE_DONE);sqlite3_finalize(q);
 }
 ok=co_reply_intention(db,argv[2],argv[3],&r,state,NULL,NULL);
 assert(sqlite3_exec(db,"ROLLBACK",NULL,NULL,NULL)==SQLITE_OK);sqlite3_close(db);
 printf("%d\n",ok);return 0;
}
'''
for arm,src in [('old',a.old),('new',a.new)]:
 code=a.out/(arm+'.c');code.write_text(PREFIX+src.read_text()+SUFFIX)
 exe=a.out/arm
 subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-Wno-unused-function','-pedantic','-I'+str(a.headers),'-I'+str(a.donor),str(code),str(a.donor/'opinions.c'),'-l:libsqlite3.so.0','-lcrypto','-o',str(exe)],check=True)
with sqlite3.connect(a.db) as db:
 pk,raw=db.execute("SELECT key,value FROM meta WHERE json_valid(value) AND json_extract(value,'$.intent')='declaration_uncertainty_reply'").fetchone()
v=json.loads(raw);policy=pk.split(':')[-1];m=v['reply_candidate']['memory_id'];e=v['reply_candidate']['event_id'];ik='expression:event-intent:'+e;hk='expression:heard-moves:'+m
def metadata(db,k,path,value):
 db.execute('UPDATE meta SET value=json_set(value,?,json(?)) WHERE key=?',(path,json.dumps(value),k))
def memory(db,col,val):db.execute('UPDATE memories SET '+col+'=? WHERE id=?',(val,m))
def event(db,col,val):db.execute('UPDATE events SET '+col+'=? WHERE id=?',(val,e))
def body(db,text):
 memory(db,'text',text)
 db.execute("UPDATE events SET payload_json=json_set(payload_json,'$.text',?) WHERE id=?",(text,e))
 digest=hashlib.sha256(text.encode()).hexdigest()
 metadata(db,pk,'$.reply_candidate.content_sha256',digest);metadata(db,ik,'$.content_sha256',digest);metadata(db,hk,'$.content_sha256',digest);metadata(db,hk,'$.spans[0].length',len(text.encode()))
def forged_hash(db):
 for k,path in [(pk,'$.reply_candidate.content_sha256'),(ik,'$.content_sha256'),(hk,'$.content_sha256')]:metadata(db,k,path,'0'*64)
cases=[
 ('valid',lambda db:None,True,True),
 ('no-owned-memory',lambda db:None,False,False),
 ('wrong-declaration-type',lambda db:metadata(db,ik,'$.declaration_act','agreement'),True,False),
 ('nonempty-question-spans',lambda db:metadata(db,ik,'$.question_spans',[{'flags':1}]),True,False),
 ('quoted-projection',lambda db:metadata(db,hk,'$.spans[0].flags',2),True,False),
 ('span-offset',lambda db:metadata(db,hk,'$.spans[0].offset',1),True,False),
 ('span-length',lambda db:metadata(db,hk,'$.spans[0].length',1),True,False),
 ('span-actor-mismatch',lambda db:metadata(db,hk,'$.actor','Henry Frankenstein'),True,False),
 ('span-source-mismatch',lambda db:metadata(db,hk,'$.source','wrong'),True,False),
 ('unsegmented',lambda db:metadata(db,hk,'$.status','unsegmented'),True,False),
 ('removed-projection',lambda db:db.execute('DELETE FROM meta WHERE key=?',(hk,)),True,False),
 ('event-source-mismatch',lambda db:event(db,'source','incorrect'),True,False),
 ('external-event',lambda db:event(db,'external',1),True,False),
 ('memory-inactive',lambda db:memory(db,'active',0),True,False),
 ('protected-tag',lambda db:memory(db,'tags_json','[" Private_Only "]'),True,False),
 ('forged-consistent-digest',forged_hash,True,False),
 ('negated-exact-digest',lambda db:body(db,'I hear Rosa Brandl say: I do not disagree.'),True,False),
 ('quoted-exact-digest',lambda db:body(db,'I hear Rosa Brandl say: "I disagree."'),True,False),
 ('compound-exact-digest',lambda db:body(db,'I hear Rosa Brandl say: I disagree. The flask is here.'),True,False),
 ('corrupt-event-body',lambda db:db.execute("UPDATE events SET payload_json=json_set(payload_json,'$.text','other') WHERE id=?",(e,)),True,False),
]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
results=[]
for state in (1,3):
 for name,mutation,owned,expected in cases:
  file=a.out/(str(state)+'-'+name+'.sqlite3');shutil.copyfile(a.db,file)
  with sqlite3.connect(file) as db:
   if state==1:
    # Synthetic seam projection of historical intention to unresolved preview.
    # No host fingerprint or ACK authentication is under test in this arm.
    metadata(db,ik,'$.status','unresolved')
   mutation(db)
  before=sha(file);res={}
  for arm in ('old','new'):
   argv=[str((a.out/arm).resolve()),str(file),policy,v['delivery_key'],v['content_sha256'],str(v['prepared_tick']),str(state),m if owned else '']
   r=subprocess.run(argv,check=True,capture_output=True,text=True)
   res[arm]=r.stdout.strip()=='1';assert sha(file)==before
  row={'state':state,'case':name,'expected':expected,'old':res['old'],'new':res['new'],'db_unchanged':True};results.append(row);print(json.dumps(row),flush=True)
  assert res['new']==expected,(row,)
(a.out/'results.json').write_text(json.dumps(results,indent=2))
