"""Cold process test of the prepared-expression ingress guard; no row edits."""
import argparse, hashlib, hmac, json, os, pathlib, shutil, sqlite3, subprocess
p=argparse.ArgumentParser()
for n in ('root','tower','out'):p.add_argument('--'+n,type=pathlib.Path,required=True)
a=p.parse_args()
a.out.mkdir()
epoch='minimus-tower-native'; secret=bytes.fromhex('33'*32)
sha=lambda b:hashlib.sha256(b).hexdigest()
def sign(*parts):return hmac.new(secret,'\n'.join(map(str,parts)).encode(),hashlib.sha256).hexdigest()
def query(db,sql,args=()):
 with sqlite3.connect(f'file:{db}?mode=ro',uri=True) as c:return c.execute(sql,args).fetchall()
policy,=query(a.tower,"SELECT substr(key,length('expression:tower-intent:')+1) FROM meta WHERE key LIKE 'expression:tower-intent:%' AND json_extract(value,'$.status')='prepared'")[0]
actor='Henry Frankenstein'
def run_case(arm, ingress):
 d=a.out/(arm+'-'+ingress);d.mkdir();db=d/'state.sqlite3';shutil.copyfile(a.tower,db)
 exe=(a.root/'research/minimus/runtime'/('build-'+arm)/'minimus-lifecycle').resolve()
 def f(name,body):
  x=d/name;x.write_text(body);return x
 def c(cmd,*args,code=0):
  proc=subprocess.run([str(exe),cmd,str(db),*map(str,args)],capture_output=True,timeout=60)
  print(json.dumps(dict(arm=arm,case=ingress,cmd=cmd,args=list(map(str,args)),code=proc.returncode,stdout=proc.stdout.decode(),stderr=proc.stderr.decode())),flush=True)
  assert proc.returncode==code,(cmd,proc.returncode,proc.stderr)
  return json.loads(proc.stdout) if code==0 else proc.stderr.decode()
 def state():
  x=c('certified-quiet-inspect');return x['waking_tick'],x['state_revision'],x['checkpoint_sha256'],c('certified-fingerprint')['state_sha256']
 def preview(code=0):return c('certified-tower-expression-preview',epoch,policy,code=code)
 before=sha(db.read_bytes());r=preview();assert r['state']=='prepared' and sha(db.read_bytes())==before
 source='local-emission:'+r['key']
 assert query(db,'SELECT count(*) FROM memories WHERE source=?',(source,))==[(0,)]
 def incoming(kind,code=0):
  tick,rev,cp,fp=state();tick=int(tick)+1
  body='I hear '+actor+' say: I cannot say' if kind=='social' else 'I am in my laboratory. I see Henry Frankenstein here with me. I see Rosa Brandl here with me. I feel well.'
  tag='L5-'+sha(body.encode())[:32] if kind=='social' else sha(body.encode())[:48]
  domain='MINIMUS:AS004:tower-social:v1' if kind=='social' else 'MINIMUS:AS004:tower-receipt:v1'
  fields=[domain,'pretorius',epoch,'observation',tag,tick,rev,cp,fp,'']
  vector='[0.2,0,0.5,0,0,0,0,0,0,0,0,0]'
  if kind=='social':fields.extend([actor,vector])
  fields.append(body);token=sign(*fields)
  args=[epoch,'observation',tag,tick,'',f('incoming-'+kind,body),f('token-'+kind,token)]
  if kind=='social':args.extend([actor,f('vector',vector)])
  return c('certified-tower-'+kind,*args,code=code)
 token=sign('MINIMUS:tower-written-sink:v1',epoch,policy,r['key'],r['digest'],'local-written-transcript')
 ackargs=(epoch,policy,f('ack',token))
 if arm=='candidate':
  incoming(ingress)
  stale=sha(db.read_bytes());preview(2);c('certified-tower-expression-ack',*ackargs,code=2)
  assert sha(db.read_bytes())==stale and query(db,'SELECT count(*) FROM memories WHERE source=?',(source,))==[(0,)]
  return {'arm':arm,'ingress':ingress,'advance_admitted':True,'prepared_recoverable':False,'heard':0}
 err=incoming(ingress,2)
 assert 'tower ingress deferred: pending public expression' in err
 assert sha(db.read_bytes())==before and preview()==r
 c('certified-tower-expression-ack',epoch,policy,f('invalid-ack','0'*64),code=2)
 assert sha(db.read_bytes())==before
 # Actual durable write, not a fabricated delivery receipt.
 with (d/'sink').open('xb') as sink:
  sink.write(r['content'].encode());sink.flush();os.fsync(sink.fileno())
 ack=c('certified-tower-expression-ack',*ackargs)
 assert ack['acknowledged'] and not ack['replayed']
 after=sha(db.read_bytes());assert c('certified-tower-expression-ack',*ackargs)['replayed'] and sha(db.read_bytes())==after
 assert query(db,'SELECT count(*) FROM memories WHERE source=?',(source,))==[(1,)]
 tick,rev,cp,fp=state();tick=int(tick)+1
 body='I exchanged a few words with Rosa Brandl.';h=sha((policy+'4').encode());tag='L104-'+h[:32]
 tok=sign('MINIMUS:AS004:tower-outcome:v1','pretorius',epoch,'action',tag,tick,rev,cp,fp,policy,h,'converse',body)
 result=c('certified-tower-outcome',epoch,'action',tag,tick,'converse',f('outcome',body),f('outcome-token',tok),policy,h)
 assert result['intention_closed'] and result['intention_status']=='kept'
 resumed=incoming(ingress)
 assert resumed['event_id'] and preview()['state']=='acknowledged'
 assert query(db,'SELECT count(*) FROM memories WHERE source=?',(source,))==[(1,)]
 return {'arm':arm,'ingress':ingress,'advance_admitted':False,'prepared_recoverable':True,'heard':1,'resubmitted_event':resumed['event_id']}
for arm in ('candidate','guard'):
 for kind in ('social','sense'):
  print(json.dumps({'verdict':run_case(arm,kind)}),flush=True)
