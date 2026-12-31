import pathlib, subprocess, shutil, json, hashlib, sqlite3, os, signal, sys
R=pathlib.Path('/tmp/nativerun');W=R/'native/research/minimus/runtime';T=R/'tower';ROOT=R/'hosttest'
EXE=W/'build-tworpt/minimus-lifecycle';EPOCH='minimus-host-recovery'
SEED=ROOT/'seed';OUT=ROOT/'before-ingress';OUT.mkdir(exist_ok=True)
HERE=pathlib.Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native(db,*args):return json.loads(subprocess.check_output([str(EXE),args[0],str(db),*map(str,args[1:])],text=True))
P=native(SEED/'native.sqlite3','certified-tower-progress',EPOCH,'-')['pending'];policy=P['policy']
preview=native(SEED/'native.sqlite3','certified-tower-expression-preview',EPOCH,policy)
assert preview['state']=='prepared'
def arm(case,name):
 d=OUT/(case+'-'+name);d.mkdir()
 for n in ('native.sqlite3','world.json','source.key'):shutil.copyfile(SEED/n,d/n)
 for n in ('world.json.events','world.json.snapshots'):shutil.copytree(SEED/n,d/n)
 db=d/'native.sqlite3';world=d/'world.json';sink=pathlib.Path(str(db)+'.written-transcript')/(policy+'.txt')
 host=W/'tower_provider'/('tower_lifecycle.previous.js' if name=='baseline' else 'tower_lifecycle.js')
 event_id=None
 def state():
  with sqlite3.connect(db) as c:
   emission=c.execute("SELECT state FROM emissions WHERE delivery_key=?",('tower-conversation:'+policy,)).fetchone()[0]
   count=c.execute("SELECT count(*) FROM memories WHERE source=?",('local-emission:tower-conversation:'+policy,)).fetchone()[0]
   rows=c.execute("SELECT created_tick,kind,source FROM memories WHERE source=? OR source LIKE ?",('local-emission:tower-conversation:'+policy,'%:'+event_id if event_id else '!none')).fetchall()
  return dict(dbsha=sha(db),worldsha=sha(world),emission=emission,self_heard=count,rows=rows,sink=sink.read_text() if sink.exists() else None,inode=sink.stat().st_ino if sink.exists() else None,
    progress=native(db,'certified-tower-progress',EPOCH,'-'))
 def run(mode='cycle',fault=None):
  cmd=['node']+(['--require',str(HERE/'fault.cjs')] if fault else [])+[str(host),str(T),str(world),EPOCH,str(db),str(EXE),str(d/'source.key'),mode]
  p=subprocess.run(cmd,env={**os.environ,'WRITTEN_CRASH':fault or ''},capture_output=True,text=True,timeout=180)
  return dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr,state=state())
 crash=None
 if case!='unwritten':
  crash=run(fault='after-ack' if case=='acknowledged' else 'before-ack')
  assert crash['rc']==-signal.SIGKILL and crash['state']['sink']==preview['content']
  assert crash['state']['self_heard']==(1 if case=='acknowledged' else 0)
 source=None
 if case not in ('current','boundary','conflict'):
  source=json.loads(subprocess.check_output(['node',str(HERE/'source-social.cjs'),str(T),str(world),'friction' if case=='friction' else 'greeting'],text=True))
  event_id=source['event']['id']+'-'+source['after']['events'][0]['sha256'][:32]
  assert source['before']==P['revision'] and source['after']['revision']!=P['revision']
  assert len(source['after']['events'])==1 and source['after']['events'][0]['kind']=='social'
 if case=='conflict':sink.write_text('conflicting test content')
 pre=state()
 direct=None
 if case not in ('current','boundary','conflict'):
  packet={'op':'pulse','request':{'id':'native_'+policy,'steps':P['dispatch_steps'],'revision':P['revision'],'choice':P['choice'],'policyRef':policy}}
  q=subprocess.run(['node',str(T/'src/doctor_world_cli.js'),str(world)],input=json.dumps(packet),text=True,capture_output=True)
  direct=dict(rc=q.returncode,stderr=q.stderr,stdout=q.stdout)
  assert q.returncode!=0 and 'Stale observation' in q.stderr and state()==pre
 boundary=None
 if case=='boundary':
  boundary=[run('reserve'),run('observe')]
  assert boundary[0]['rc']==0 and boundary[1]['rc']!=0 and all(x['state']==pre for x in boundary)
 recovered=run();post=recovered['state'];repeat=None
 if case in ('current','boundary'):
  good=recovered['rc']==0 and json.loads(recovered['stdout'])['terminal'] and post['self_heard']==1 and post['inode']==pre['inode']
 elif case=='conflict':
  good=recovered['rc']!=0 and 'Written sink conflict' in recovered['stderr'] and pre==post
 elif case=='unwritten':
  good=recovered['rc']!=0 and 'first written delivery deferred' in recovered['stderr'] and pre==post
 else:
  # The physical reservation is stale. Do NOT pretend the action completed.
  assert recovered['rc']!=0
  good=post['self_heard']==1 and post['inode']==pre['inode'] and post['progress']['cursor']==source['after']['cursor'] and post['progress']['pending']['policy']==policy and post['worldsha']==pre['worldsha'] and 'at pulse' in recovered['stderr']
  if good:
   ticks=sorted(post['rows'])
   assert len(ticks)==2 and ticks[0][2].startswith('local-emission:') and ticks[1][2].endswith(':'+event_id),ticks
   repeat=run();assert repeat['rc']!=0 and repeat['state']==post
  elif name=='baseline' and case in ('greeting','friction'):
   assert 'tower ingress deferred' in recovered['stderr'] and post['self_heard']==0 and post['progress']['cursor']==pre['progress']['cursor']
 if not (name=='baseline' and case in ('greeting','friction')):assert good,(case,name,recovered)
 else:assert not good
 (d/'receipt.json').write_text(json.dumps(dict(case=case,arm=name,passed=good,crash=crash,source=source,pre=pre,direct=direct,boundary=boundary,recovered=recovered,repeat=repeat),indent=2))
 print(json.dumps(dict(case=case,arm=name,passed=good,self_heard=post['self_heard'],cursor=post['progress']['cursor'],event_id=event_id,rc=recovered['rc'],pending=post['progress']['pending'] is not None)),flush=True)
for case in (sys.argv[1:] or ('greeting','friction','current','unwritten','acknowledged','conflict','boundary')):
 for name in ('baseline','candidate'):arm(case,name)
