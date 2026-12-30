import argparse, hashlib, hmac, json, os, pathlib, shutil, sqlite3, subprocess, sys
p=argparse.ArgumentParser()
for k in ('root','tower','out'):p.add_argument('--'+k,type=pathlib.Path,required=True)
a=p.parse_args()
for k,v in vars(a).items():setattr(a,k,v.resolve())
sys.path[:0]=[str(a.root/'research/minimus/runtime'),str(a.root)]
from test_rt_n01 import envelope
from test_rt_n06 import frozen_copy,table
from doctor_lives.small_tower import initialize_tower,SmallTowerSource
from doctor_lives.organs import SixOrganRuntime
from doctor_lives.neural import ACTIONS
a.out.mkdir()
epoch='minimus-tower-native'
key='33'*32
actor='Henry Frankenstein'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def signed(domain,*parts):
 return hmac.new(bytes.fromhex(key),'\n'.join((domain,'pretorius',*map(str,parts))).encode(),hashlib.sha256).hexdigest()
def call(exe,*args,code=0,fault=None):
 env=dict(os.environ,PATH='/nonexistent')
 if fault:env['MINIMUS_RT_FAULT']=fault
 r=subprocess.run([str(exe),*map(str,args)],env=env,capture_output=True,timeout=60)
 print(json.dumps(dict(command=list(map(str,args)),exe=exe.parent.name,code=r.returncode,stdout=r.stdout.decode(errors='replace'),stderr=r.stderr.decode(errors='replace'))),flush=True)
 assert r.returncode==code,(args,r.returncode,r.stderr)
 return json.loads(r.stdout) if not code else None
def f(d,n,s):
 p=d/n;p.write_text(s,encoding='utf8');return p
rt=a.root/'research/minimus/runtime'
base=rt/('build-'+os.environ.get('INIT_ARM','challenge'))/'minimus-lifecycle'
world=a.out/'world.json'; founder=a.out/'founder'
initialize_tower(founder,a.tower,world,epoch=epoch)
SmallTowerSource(a.tower,world).snapshot()
ref=SixOrganRuntime.open(founder)._port.brain
source=a.out/'source.sqlite3';frozen_copy(ref.store.path,source)
with sqlite3.connect(source) as db:
 db.execute("CREATE TABLE minimus_native_sources(source_id TEXT PRIMARY KEY NOT NULL,source_type TEXT NOT NULL,key_hex TEXT NOT NULL)")
 db.execute("INSERT INTO minimus_native_sources VALUES('small-tower','world',?)",(key,))
pack=a.out/'start.minp';pack.write_bytes(envelope(ref.neural,ref.neural_path.read_bytes(),ACTIONS))
initial=a.out/'initial.sqlite3'
call(base,'init-certified-quiet',initial,source,pack,digest(pack),call(base,'certified-quiet-source-digest',source)['custody_sha256'])
def exercise(arm, second_actor, second_question, intervening=False, topic="a polished instrument", label="base",first_actor=actor):
 d=a.out/(arm+'-'+label+'-'+second_actor.split()[0]+'-'+sha(second_question.encode())[:8]+('-intervene' if intervening else ''));d.mkdir()
 db=d/'dialogue.sqlite3';shutil.copyfile(initial,db);exe=rt/('build-'+arm)/'minimus-lifecycle'
 def c(*x,**kwargs):return call(exe,*x,**kwargs)
 def state():
  s=c('certified-quiet-inspect',db)
  return int(s['waking_tick']),s['state_revision'],s['checkpoint_sha256'],c('certified-fingerprint',db)['state_sha256']
 def social(n,who,body):
  tick,rev,cp,fp=state();tag='L'+str(n)+'-'+sha(body.encode())[:32];text='I hear '+who+' say: '+body
  vector=json.dumps([.2,0,.5,0,0,0,0,0,0,0,0,0],separators=(',',':'))
  tok=signed('MINIMUS:AS004:tower-social:v1',epoch,'observation',tag,tick+1,rev,cp,fp,'',who,vector,text)
  result=c('certified-tower-social',db,epoch,'observation',tag,tick+1,'',f(d,'text-'+str(n),text),f(d,'tok-'+str(n),tok),who,f(d,'vector-'+str(n),vector))
  return result['event_id']
 def sense(n,who):
  tick,rev,cp,fp=state();tag=sha((str(n)+who).encode())[:48]
  body='I am in my laboratory. I see Henry Frankenstein here with me. I see Rosa Brandl here with me. I feel well.'
  tok=signed('MINIMUS:AS004:tower-receipt:v1',epoch,'observation',tag,tick+1,rev,cp,fp,'',body)
  c('certified-tower-sense',db,epoch,'observation',tag,tick+1,'',f(d,'obs-'+str(n),body),f(d,'obs-token-'+str(n),tok))
 def reply(n,who,event):
  tick,rev,cp,fp=state();revision=sha((str(n)+who).encode())
  packet=json.dumps([dict(key='converse',text='I could speak with '+who+'.',tendency='approach',regulatory=0)],separators=(',',':'))
  tok=signed('MINIMUS:AS004:tower-situated:v1',epoch,'observation',revision,tick,rev,cp,fp,packet)
  selection=c('certified-tower-situated',db,epoch,'observation',revision,f(d,'offers-'+str(n),packet),f(d,'offer-tok-'+str(n),tok))
  policy=selection['policy_id'];before=digest(db);prior=c('certified-tower-expression-preview',db,epoch,policy);assert digest(db)==before
  data=prior['content'].encode();assert sha(data)==prior['digest']
  with (d/('sink-'+str(n))).open('xb') as sink:sink.write(data);sink.flush();os.fsync(sink.fileno())
  msg='\n'.join(('MINIMUS:tower-written-sink:v1',epoch,policy,prior['key'],prior['digest'],'local-written-transcript'))
  token=hmac.new(bytes.fromhex(key),msg.encode(),hashlib.sha256).hexdigest()
  before=digest(db);c('certified-tower-expression-ack',db,epoch,policy,f(d,'invalid-'+str(n),'0'*64),code=2);assert digest(db)==before
  args=('certified-tower-expression-ack',db,epoch,policy,f(d,'ack-'+str(n),token))
  ack=c(*args);assert ack['acknowledged']
  before=digest(db);assert c(*args)['replayed'];assert digest(db)==before
  rows=table(db,'SELECT value FROM meta WHERE key=?',('expression:event-intent:'+event,));event_intent=json.loads(rows[0][0]) if rows else None
  audit=json.loads(table(db,'SELECT value FROM meta WHERE key=?',('expression:tower-intent:'+policy,))[0][0])
  print(json.dumps(dict(result=True,arm=arm,case=label,step=n,actor=who,question_event=event,selected=selection['selected_action'],reply=prior['content'],intent=event_intent,audit=audit,ack=ack)),flush=True)
  # Controlled synthetic provider completion, signed under the enrolled lab key.
  # No database rows are edited after enrollment.
  tick,rev,cp,fp=state();source_hash=sha((policy+str(n)).encode());tag='L'+str(100+n)+'-'+source_hash[:32]
  body='I exchanged a few words with Rosa Brandl.'
  tok=signed('MINIMUS:AS004:tower-outcome:v1',epoch,'action',tag,tick+1,rev,cp,fp,policy,source_hash,'converse',body)
  outcome=c('certified-tower-outcome',db,epoch,'action',tag,tick+1,'converse',f(d,'outcome-'+str(n),body),f(d,'outcome-token-'+str(n),tok),policy,source_hash)
  assert outcome['intention_closed'] and outcome['intention_status']=='kept'
  before=digest(db);later=c('certified-tower-expression-preview',db,epoch,policy);assert later['state']=='acknowledged' and later['digest']==prior['digest'];assert digest(db)==before
  assert c(*args)['replayed'];assert digest(db)==before
  return prior['content'],event_intent,audit,policy,args,prior['digest']
 ev=social(1,first_actor,'How do you feel about '+topic+'?')
 sense(1,first_actor)
 first=reply(1,first_actor,ev)
 if intervening:social(8,'Rosa Brandl','The flask is on the bench.')
 ev=social(2,second_actor,second_question)
 sense(2,second_actor)
 second=reply(2,second_actor,ev)
 prior_policy,prior_args,prior_digest=first[3:];before=digest(db);historical=c('certified-tower-expression-preview',db,epoch,prior_policy);assert historical['state']=='acknowledged' and historical['digest']==prior_digest;assert digest(db)==before
 assert c(*prior_args)['replayed'];assert digest(db)==before
 return first,second
cases=json.loads(pathlib.Path(os.environ['FIXTURE']).read_text())
for arm in os.environ.get('ARMS','scope').split(','):
 for case in cases:
  first,second=exercise(arm,case['actor'],case['question'],case['intervene'],case['topic'],case['id'],case.get('first_actor',actor))
  expected=case['expected'];actual=second[2]['intent']
  is_decl=case['question'] in ('I disagree.','I am not convinced.')
  if expected=='no_declaration' or (arm=='challenge' and is_decl):
   assert not second[1] or 'declaration_act' not in second[1],second[1]
   assert actual not in ('grounded_opinion_challenge','declaration_uncertainty_reply','deferred_reply_challenge'),actual
   expected=actual
  elif is_decl:
   assert second[1]['declaration_act']=='disagreement' and second[1]['question_spans']==[],second[1]
   if actual=='declaration_uncertainty_reply':assert second[0]=='I am not sure what you object to.',second[0]
  print(json.dumps(dict(case_verdict=True,arm=arm,case=case['id'],expected=expected,actual=actual,pass_=actual==expected)),flush=True)
  # Preserve unexpected held-out failures and continue the matched replay.
  if actual=='grounded_opinion_challenge' and case['line']:
   assert second[0]==case['line'], (case,second[0])
