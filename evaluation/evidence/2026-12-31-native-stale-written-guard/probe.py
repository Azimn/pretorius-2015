import pathlib, subprocess, shutil, json, hashlib, sqlite3, os
R=pathlib.Path('/tmp/nativerun');W=R/'native/research/minimus/runtime';T=R/'tower';ROOT=R/'hosttest'
EXE=W/'build-tworpt/minimus-lifecycle';EPOCH='minimus-host-recovery'
SEED=ROOT/'seed';OUT=ROOT/'runs';OUT.mkdir()
def proc(cmd):
 p=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,timeout=180)
 return dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def native(db,*args):return json.loads(subprocess.check_output([str(EXE),args[0],str(db),*map(str,args[1:])],text=True))
P=native(SEED/'native.sqlite3','certified-tower-progress',EPOCH,'-')['pending']; policy=P['policy']
preview=native(SEED/'native.sqlite3','certified-tower-expression-preview',EPOCH,policy)
assert preview['state']=='prepared'
print(json.dumps({'seed':P,'preview':preview,'dbsha':sha(SEED/'native.sqlite3')}),flush=True)
mut="""const path=require('node:path');const root=process.argv[1],file=process.argv[2],mode=process.argv[3];
const S=require(path.join(root,'src/store')),H=require(path.join(root,'src/history'));
const s=S.load(file,H.externalIdentity(path.join(root,'identity.json')),H.readCanon(path.join(root,'canon/Pretorius_v12_450_Events_Complete.jsonl')));
if(mode==='depart')s.people.visitor_01.present=false;else s.needs.comfort-=1;
S.save(file,s);"""
def original(world):
 return json.loads(subprocess.check_output(['node',str(T/'src/doctor_world_cli.js'),str(world)],input=json.dumps({'op':'observe','after':0}),text=True))
def state(db,world,sink):
 with sqlite3.connect(db) as c:
  row=c.execute("SELECT state FROM emissions WHERE delivery_key=?",('tower-conversation:'+policy,)).fetchone()
  count=c.execute("SELECT count(*) FROM memories WHERE source=?",('local-emission:tower-conversation:'+policy,)).fetchone()[0]
 return dict(dbsha=sha(db),worldsha=sha(world),revision=original(world)['revision'],cursor=original(world)['cursor'],state=row[0],self_heard=count,sink=sink.read_text() if sink.exists() else None)
def arm(case,name):
 d=OUT/(case+'-'+name);d.mkdir()
 for n in ('native.sqlite3','world.json','source.key'):shutil.copyfile(SEED/n,d/n)
 for n in ('world.json.events','world.json.snapshots'):shutil.copytree(SEED/n,d/n)
 db=d/'native.sqlite3';world=d/'world.json';sink=pathlib.Path(str(db)+'.written-transcript')/(policy+'.txt')
 host=W/'tower_provider'/('tower_lifecycle.baseline.js' if name=='baseline' else 'tower_lifecycle.js')
 def run(mode):return proc(['node',host,T,world,EPOCH,db,EXE,d/'source.key',mode])
 if case in ('depart','comfort','prewritten','conflict'):
  subprocess.run(['node','-e',mut,str(T),str(world),'comfort' if case=='comfort' else 'depart'],check=True)
  assert original(world)['revision']!=P['revision']
  assert original(world)['cursor']==original(SEED/'world.json')['cursor']
 if case in ('prewritten','conflict'):
  sink.parent.mkdir();sink.write_text(preview['content'] if case=='prewritten' else 'wrong contents')
  with sink.open('rb') as f:os.fsync(f.fileno())
 before=state(db,world,sink)
 modes=['reserve','dispatch','dispatch','cycle'] if case=='current' else ['dispatch'] if case!='observe' else ['observe']
 records=[]
 for mode in modes:
  r=run(mode);records.append({'mode':mode,**r,'state':state(db,world,sink)})
 after=records[-1]['state']
 if case in ('depart','comfort','prewritten','conflict'):
  # Independent untouched original CLI proves the old revision is stale.
  q={'op':'pulse','request':{'id':'native_'+policy,'steps':P['dispatch_steps'],'revision':P['revision'],'choice':P['choice'],'policyRef':policy}}
  direct=subprocess.run(['node',str(T/'src/doctor_world_cli.js'),str(world)],input=json.dumps(q),text=True,capture_output=True)
  assert direct.returncode!=0 and 'Stale observation' in direct.stderr
  assert sha(world)==after['worldsha']
  records[-1]['direct_original_refusal']=direct.stderr
 if case in ('depart','comfort'):
  assert records[-1]['rc']!=0
  if name=='candidate':
   assert 'first written delivery deferred' in records[-1]['stderr']
   assert before==after
  else:
   assert 'Lifecycle command refused:' in records[-1]['stderr'] and 'at pulse' in records[-1]['stderr']
   assert after['sink']==preview['content'] and after['self_heard']==1
 elif case=='prewritten':
  assert records[-1]['rc']!=0 and 'Lifecycle command refused:' in records[-1]['stderr'] and 'at pulse' in records[-1]['stderr']
  assert after['sink']==preview['content'] and after['self_heard']==1
 elif case=='conflict':
  assert records[-1]['rc']!=0 and before==after
 elif case=='observe':
  assert records[-1]['rc']!=0 and before==after
 elif case=='current':
  assert all(x['rc']==0 for x in records)
  assert records[0]['state']==before
  assert records[1]['state']['sink']==preview['content'] and records[1]['state']['self_heard']==1
  assert records[2]['state']['self_heard']==1
  assert (json.loads(records[2]['stdout']).get('pulse_receipt',{}).get('replayed') is True or json.loads(records[2]['stdout']).get('recovered') is True)
  assert after['self_heard']==1 and json.loads(records[-1]['stdout'])['terminal']
 (d/'receipt.json').write_text(json.dumps(dict(case=case,arm=name,before=before,records=records),indent=2))
 print(json.dumps(dict(case=case,arm=name,before=before,after=after,rcs=[x['rc'] for x in records])),flush=True)
for case in ('depart','comfort','prewritten','conflict','observe','current'):
 for name in ('baseline','candidate'):arm(case,name)
