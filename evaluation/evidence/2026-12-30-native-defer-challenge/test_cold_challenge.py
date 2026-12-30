"""Direct actual native co_reply_intention test on disposable copies of a
previously authenticated delivered explicit deferral. Mutations intentionally bypass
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
  char *id=strtok(argv[7],",");
  while(id){
  assert(sqlite3_prepare_v2(db,"INSERT INTO temp.rt10_memory_owned VALUES(?1)",-1,&q,NULL)==SQLITE_OK);
  assert(TEXT(1,id)&&sqlite3_step(q)==SQLITE_DONE);sqlite3_finalize(q);id=strtok(NULL,",");}
 }
 ok=co_reply_intention(db,argv[2],argv[3],&r,state,NULL,NULL);
 assert(sqlite3_exec(db,"ROLLBACK",NULL,NULL,NULL)==SQLITE_OK);sqlite3_close(db);
 printf("%d\n",ok);return 0;
}
'''
for arm,src in [('old',a.old),('new',a.new)]:
 code=a.out/(arm+'.c');code.write_text(PREFIX+src.read_text()+SUFFIX)
 exe=a.out/arm
 subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-Wno-unused-function','-pedantic','-DMINIMUS_PRETORIUS_DECLARATION','-I'+str(a.headers),'-I'+str(a.donor),str(code),str(a.donor/'opinions.c'),'-l:libsqlite3.so.0','-lcrypto','-o',str(exe)],check=True)
with sqlite3.connect(a.db) as db:
 pk,raw=db.execute("SELECT key,value FROM meta WHERE json_valid(value) AND json_extract(value,'$.intent')='deferred_reply_challenge'").fetchone()
 v=json.loads(raw);policy=pk.split(':')[-1]
 ownedids=[r[0] for r in db.execute('SELECT id FROM memories')]
 m=v['reply_candidate']['memory_id'];e=v['reply_candidate']['event_id'];ik='expression:event-intent:'+e;hk='expression:heard-moves:'+m
 iv=json.loads(db.execute('SELECT value FROM meta WHERE key=?',(ik,)).fetchone()[0])
 oldpk='expression:tower-intent:'+v['reply_prior_policy']
 ov=json.loads(db.execute('SELECT value FROM meta WHERE key=?',(oldpk,)).fetchone()[0])
 om=ov['reply_candidate']['memory_id'];oe=ov['reply_candidate']['event_id'];oik='expression:event-intent:'+oe;ohk='expression:heard-moves:'+om
 oiv=json.loads(db.execute('SELECT value FROM meta WHERE key=?',(oik,)).fetchone()[0])
 selfm=ov['self_heard_memory_id'];selfe=ov['self_heard_event_id']
 body=db.execute('SELECT text FROM memories WHERE id=?',(m,)).fetchone()[0]
 other="I hear "+v['reply_candidate']['actor']+" say: How do you feel about a polished instrument?"
 if other==body:other="I hear "+v['reply_candidate']['actor']+" say: How do you feel about applause before the end?"
def metadata(db,k,path,value): db.execute('UPDATE meta SET value=json_set(value,?,json(?)) WHERE key=?',(path,json.dumps(value),k))
def tags(db,mid,value):db.execute('UPDATE memories SET tags_json=? WHERE id=?',(json.dumps(value),mid))
def delete(db,k):db.execute('DELETE FROM meta WHERE key=?',(k,))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def changed_body(db,pk,ik,hk,mid,eid,body):
 db.execute('UPDATE memories SET text=? WHERE id=?',(body,mid))
 db.execute("UPDATE events SET payload_json=json_set(payload_json,'$.text',?) WHERE id=?",(body,eid))
 h=hashlib.sha256(body.encode()).hexdigest()
 for k,path in [(pk,'$.reply_candidate.content_sha256'),(ik,'$.content_sha256'),(hk,'$.content_sha256')]:metadata(db,k,path,h)
 metadata(db,hk,'$.spans[0].length',len(body.encode()))
def change_topic(db):
 changed_body(db,pk,ik,hk,m,e,other)
 metadata(db,ik,'$.question_spans[0].length',len(other.encode()))
def cases():
 return [
 ('valid',lambda db:None,None,True),
 ('missing-ownership',lambda db:None,m,False),
 ('projection-absent',lambda db:delete(db,hk),None,False),
 ('projection-offset',lambda db:metadata(db,hk,'$.spans[0].offset',1),None,False),
 ('projection-length',lambda db:metadata(db,hk,'$.spans[0].length',1),None,False),
 ('projection-quoted',lambda db:metadata(db,hk,'$.spans[0].flags',2),None,False),
 ('projection-other-actor',lambda db:metadata(db,hk,'$.actor','Someone else'),None,False),
 ('projection-other-source',lambda db:metadata(db,hk,'$.source','incorrect'),None,False),
 ('projection-other-digest',lambda db:metadata(db,hk,'$.content_sha256','0'*64),None,False),
 ('projection-other-authority',lambda db:metadata(db,hk,'$.authority','inferred'),None,False),
 ('projection-unsegmented',lambda db:metadata(db,hk,'$.status','unsegmented'),None,False),
 ('intent-span-offset',lambda db:metadata(db,ik,'$.question_spans[0].offset',1),None,False),
 ('intent-span-length',lambda db:metadata(db,ik,'$.question_spans[0].length',1),None,False),
 ('protected-tag',lambda db:tags(db,m,[' Private_Only ']),None,False),
 ('non-text-tags',lambda db:tags(db,m,[42]),None,False),
 ('non-array-tags',lambda db:tags(db,m,{'untrusted':'ordinary'}),None,False),
 ('intent-label-mismatch',lambda db:metadata(db,ik,'$.declaration_act','agreement'),None,False),
 ('event-body-mismatch',lambda db:db.execute("UPDATE events SET payload_json=json_set(payload_json,'$.text','wrong') WHERE id=?",(e,)),None,False),
 ('memory-body-mismatch',lambda db:db.execute("UPDATE memories SET text='wrong' WHERE id=?",(m,)),None,False),
 ('memory-external',lambda db:db.execute("UPDATE memories SET external=1 WHERE id=?",(m,)),None,False),
 ('prior-policy-social',lambda db:db.execute("UPDATE policy_decisions SET selected_action='approach' WHERE id=?",(oiv['policy_id'],)),None,False),
 ('prior-policy-missing',lambda db:metadata(db,oik,'$.policy_id','absent'),None,False),
 ('prior-thought-missing',lambda db:metadata(db,oik,'$.thought_id','absent'),None,False),
 ('prior-intent-relabel',lambda db:metadata(db,oik,'$.intent','consider_reply'),None,False),
 ('prior-link-missing',lambda db:metadata(db,pk,'$.reply_prior_policy','absent'),None,False),
 ('prior-act-wrong',lambda db:metadata(db,pk,'$.reply_act','why'),None,False),
 ('prior-not-resolved',lambda db:metadata(db,oldpk,'$.status','prepared'),None,False),
 ('prior-wrong-actor',lambda db:metadata(db,oldpk,'$.reply_candidate.actor','Henry Frankenstein'),None,False),
 ('prior-wrong-kind',lambda db:metadata(db,oldpk,'$.intent','grounded_opinion_reply'),None,False),
 ('prior-unowned',lambda db:None,om,False),
 ('self-unowned',lambda db:None,selfm,False),
 ('prior-projection-missing',lambda db:delete(db,ohk),None,False),
 ('prior-protected',lambda db:tags(db,om,['protected']),None,False),
 ('self-protected',lambda db:tags(db,selfm,['protected']),None,False),
 ('prior-no-ack',lambda db:db.execute("UPDATE emissions SET state='prepared' WHERE delivery_key=?",(ov['delivery_key'],)),None,False),
 ('prior-sink-wrong',lambda db:db.execute("UPDATE emissions SET sink_id='wrong' WHERE delivery_key=?",(ov['delivery_key'],)),None,False),
 ('prior-spoken-bytes',lambda db:db.execute("UPDATE emissions SET content='different' WHERE delivery_key=?",(ov['delivery_key'],)),None,False),
 ('prior-self-body',lambda db:db.execute("UPDATE memories SET text='different' WHERE id=?",(selfm,)),None,False),
 ('prior-self-event',lambda db:db.execute("UPDATE events SET payload_json=json_set(payload_json,'$.text','different') WHERE id=?",(selfe,)),None,False),
 ('current-topic-shift',change_topic,None,False),
 ('current-intent-relabel',lambda db:metadata(db,ik,'$.intent','defer'),None,False),
 ]
results=[]
for state in (1,3):
 for name,mutation,excluded,expected in cases():
  file=a.out/(str(state)+'-'+name+'.sqlite3');shutil.copyfile(a.db,file)
  with sqlite3.connect(file) as db:
   if state==1:metadata(db,ik,'$.status','unresolved')
   mutation(db)
  before=sha(file);res={}
  for arm in ('old','new'):
   argv=[str((a.out/arm).resolve()),str(file),policy,v['delivery_key'],v['content_sha256'],str(v['prepared_tick']),str(state),','.join(x for x in ownedids if x!=excluded)]
   r=subprocess.run(argv,check=True,capture_output=True,text=True)
   res[arm]=r.stdout.strip()=='1';assert sha(file)==before
  row={'state':state,'case':name,'expected':expected,'old':res['old'],'new':res['new'],'db_unchanged':True};results.append(row);print(json.dumps(row),flush=True)
  assert res['new']==expected,row
  file.unlink()
(a.out/'results.json').write_text(json.dumps(results,indent=2))
