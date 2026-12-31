import argparse, hashlib, hmac, json, os, pathlib, shutil, sqlite3, subprocess, sys
p=argparse.ArgumentParser()
for k in ('root','tower','out'):p.add_argument('--'+k,type=pathlib.Path,required=True)
a=p.parse_args()
for k,v in vars(a).items():setattr(a,k,v.resolve())
def table(db,sql,params=()):
 with sqlite3.connect(db) as conn: return conn.execute(sql,params).fetchall()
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
initial=a.out/'initial.sqlite3'
shutil.copyfile(a.tower,initial) # immutable enrolled initial DB from parent archive
def exercise(arm, second_actor, second_question, intervening=False, topic="a polished instrument", label="base",first_actor=actor,third_question=None,third_actor=None,fourth_question=None,fourth_actor=None,intervening_fourth=False,fifth_question=None,fifth_actor=None,intervening_fifth=False,sixth_question=None,sixth_actor=None,intervening_sixth=False,seventh_question=None,seventh_actor=None,intervening_seventh=False):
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
 def sense(n,who,changed=False):
  tick,rev,cp,fp=state();tag=sha((str(n)+who).encode())[:48]
  body='I am in my laboratory. I see Henry Frankenstein here with me. I see Rosa Brandl here with me. I feel well.'
  if changed:body=body.replace('I feel well.','I feel weary.')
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
 third=None
 if third_question:
  who=third_actor or second_actor
  ev=social(3,who,third_question)
  sense(3,who)
  third=reply(3,who,ev)
 fourth=None
 if fourth_question:
  if intervening_fourth:social(8,'Rosa Brandl','The flask is on the bench.')
  who=fourth_actor or third_actor or second_actor
  ev=social(4,who,fourth_question)
  sense(4,who)
  fourth=reply(4,who,ev)
 fifth=None
 if fifth_question:
  if intervening_fifth:social(9,"Rosa Brandl","The flask is on the bench.")
  who=fifth_actor or fourth_actor or third_actor or second_actor
  if os.environ['MODE']=='before':sense(23,who)
  ev=social(5,who,fifth_question)
  if os.environ['MODE'] in ('after','after-changed','both','two-changed','three'):sense(24,who,os.environ['MODE']=='after-changed')
  if os.environ['MODE'] in ('both','two-changed','three'):sense(25,who,os.environ['MODE']=='two-changed')
  if os.environ['MODE']=='three':sense(27,who)
  if os.environ['MODE']=='other-social':social(26,'Rosa Brandl','The flask is on the bench.')

  sense(5,who)
  fifth=reply(5,who,ev)
 sixth=None
 if sixth_question:
  if intervening_sixth:social(10,"Rosa Brandl","The flask is on the bench.")
  who=sixth_actor or fifth_actor or fourth_actor or third_actor or second_actor
  ev=social(6,who,sixth_question)
  sense(6,who)
  sixth=reply(6,who,ev)
 seventh=None
 if seventh_question:
  if intervening_seventh:social(11,"Rosa Brandl","The flask is on the bench.")
  who=seventh_actor or sixth_actor or fifth_actor or fourth_actor or third_actor or second_actor
  ev=social(7,who,seventh_question)
  sense(7,who)
  seventh=reply(7,who,ev)
 prior_policy,prior_args,prior_digest=first[3:];before=digest(db);historical=c('certified-tower-expression-preview',db,epoch,prior_policy);assert historical['state']=='acknowledged' and historical['digest']==prior_digest;assert digest(db)==before
 assert c(*prior_args)['replayed'];assert digest(db)==before
 return first,second,third,fourth,fifth,sixth,seventh
cases=json.loads(pathlib.Path(os.environ['FIXTURE']).read_text())
for arm in os.environ.get('ARMS','scope').split(','):
 for case in cases:
  first,second,third,fourth,fifth,sixth,seventh=exercise(arm,case['actor'],case['question'],False,case['topic'],case['id'],actor,case['third'],case.get('third_actor'),case.get('fourth'),case.get('fourth_actor'),case.get('intervening_fourth',False),case.get('fifth'),case.get('fifth_actor'),case.get('intervening_fifth',False),case.get('sixth'),case.get('sixth_actor'),case.get('intervening_sixth',False),case.get('seventh'),case.get('seventh_actor'),case.get('intervening_seventh',False))
  expected=case['expected']
  final=seventh or sixth or fifth or fourth or third
  actual=final[2]['intent']
  line=final[0]
  passed=actual==expected and (not case.get('line') or line==case['line'])
  print(json.dumps(dict(case_verdict=True,arm=arm,case=case['id'],expected=expected,actual=actual,line=line,pass_=passed)),flush=True)
