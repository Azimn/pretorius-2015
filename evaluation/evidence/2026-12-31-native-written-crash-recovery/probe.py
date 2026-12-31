import pathlib, subprocess, shutil, json, hashlib, sqlite3, os, signal
R=pathlib.Path('/tmp/nativerun');W=R/'native/research/minimus/runtime';T=R/'tower';ROOT=R/'hosttest'
EXE=W/'build-tworpt/minimus-lifecycle';EPOCH='minimus-host-recovery'
SEED=ROOT/'seed';OUT=ROOT/'crashes';OUT.mkdir()
FAULT=pathlib.Path(__file__).with_name('fault.cjs')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native(db,*args):return json.loads(subprocess.check_output([str(EXE),args[0],str(db),*map(str,args[1:])],text=True))
P=native(SEED/'native.sqlite3','certified-tower-progress',EPOCH,'-')['pending'];policy=P['policy']
preview=native(SEED/'native.sqlite3','certified-tower-expression-preview',EPOCH,policy)
assert preview['state']=='prepared'
def state(db,world,sink):
 with sqlite3.connect(db) as c:
  row=c.execute("SELECT state FROM emissions WHERE delivery_key=?",('tower-conversation:'+policy,)).fetchone()
  count=c.execute("SELECT count(*) FROM memories WHERE source=?",('local-emission:tower-conversation:'+policy,)).fetchone()[0]
 req=json.loads(subprocess.check_output(['node','-e',"""const path=require('node:path'),root=process.argv[1],file=process.argv[2];const S=require(path.join(root,'src/store')),H=require(path.join(root,'src/history'));const s=S.load(file,H.externalIdentity(path.join(root,'identity.json')),H.readCanon(path.join(root,'canon/Pretorius_v12_450_Events_Complete.jsonl')));console.log(JSON.stringify(s.doctorWorld.requests));""",str(T),str(world)],text=True))
 return dict(dbsha=sha(db),worldsha=sha(world),emission=row[0],self_heard=count,sink=sink.read_text() if sink.exists() else None,
   inode=sink.stat().st_ino if sink.exists() else None,request=req.get('native_'+policy),files=sorted(p.name for p in sink.parent.glob('*.txt')))
def arm(case,name):
 d=OUT/(case+'-'+name);d.mkdir()
 for n in ('native.sqlite3','world.json','source.key'):shutil.copyfile(SEED/n,d/n)
 for n in ('world.json.events','world.json.snapshots'):shutil.copytree(SEED/n,d/n)
 db=d/'native.sqlite3';world=d/'world.json';sink=pathlib.Path(str(db)+'.written-transcript')/(policy+'.txt')
 host=W/'tower_provider'/('tower_lifecycle.previous.js' if name=='baseline' else 'tower_lifecycle.js')
 def run(mode='cycle',fault=None):
  cmd=['node']+(['--require',str(FAULT)] if fault else [])+[str(host),str(T),str(world),EPOCH,str(db),str(EXE),str(d/'source.key'),mode]
  p=subprocess.run(cmd,env={**os.environ,'WRITTEN_CRASH':fault or ''},capture_output=True,text=True,timeout=180)
  return dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr,state=state(db,world,sink))
 fault=case if case in ('before-ack','after-ack','after-pulse') else 'after-ack'
 before=state(db,world,sink);crash=run(fault=fault);s=crash['state']
 assert crash['rc']==-signal.SIGKILL and s['sink']==preview['content'] and len(s['files'])==1
 assert s['self_heard']==(0 if fault=='before-ack' else 1)
 assert bool(s['request'])==(fault=='after-pulse')
 if case=='missing':sink.rename(d/'removed-original.txt')
 if case=='conflict':sink.write_text('conflicting test content')
 pre=state(db,world,sink); recovered=run(); post=recovered['state']
 if case in ('missing','conflict'):
  good=recovered['rc']!=0 and pre==post
  if case=='missing' and name=='baseline':assert recovered['rc']==0 and post['sink']==preview['content'] and post['self_heard']==1
  else:assert good
 else:
  good=recovered['rc']==0 and json.loads(recovered['stdout'])['terminal'] and post['self_heard']==1 and post['sink']==s['sink'] and post['inode']==s['inode'] and len(post['files'])==1 and post['request'] is not None
  if case=='after-pulse':good=good and post['request']==s['request']
  assert good
 records=dict(case=case,arm=name,passed=good,before=before,crash=crash,pre=pre,recovered=recovered)
 (d/'receipt.json').write_text(json.dumps(records,indent=2))
 print(json.dumps({'case':case,'arm':name,'passed':good,'kill':crash['rc'],'before_ack':s['self_heard'],'after_ack':post['self_heard'],'recover_rc':recovered['rc'],'sink_preserved':pre['inode']==post['inode'],'request':bool(post['request'])}),flush=True)
for case in ('before-ack','after-ack','after-pulse','missing','conflict'):
 for name in ('baseline','candidate'):arm(case,name)
