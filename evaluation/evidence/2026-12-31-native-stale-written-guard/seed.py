import sys, pathlib, hashlib, json, sqlite3, subprocess
R=pathlib.Path('/tmp/nativerun/native'); T=R.parent/'tower'; W=R/'research/minimus/runtime'
sys.path[:0]=[str(R),str(W)]
from doctor_lives.small_tower import initialize_tower
from doctor_lives.organs import SixOrganRuntime
from doctor_lives.neural import ACTIONS
from test_rt_n01 import envelope
from test_rt_n06 import frozen_copy
out=R.parent/'hosttest/seed';out.mkdir()
epoch='minimus-host-recovery'; world=out/'world.json'; founder=out/'founder'
initialize_tower(founder,T,world,epoch=epoch)
brain=SixOrganRuntime.open(founder)._port.brain
js="""const path=require('node:path');const root=process.argv[1],file=process.argv[2];
const S=require(path.join(root,'src/store')),H=require(path.join(root,'src/history'));
const s=S.load(file,H.externalIdentity(path.join(root,'identity.json')),H.readCanon(path.join(root,'canon/Pretorius_v12_450_Events_Complete.jsonl')));
const p=s.people.visitor_01;p.present=true;p.room=s.location;p.arrivalTick=s.clock.centibeats;
p.manuallyIntroduced=false;p.targetRoom=null;p.travelRemaining=0;p.lastVisitDay=s.clock.day;
s.needs.energy=78;s.needs.hunger=18;s.needs.company=0;S.save(file,s);"""
subprocess.run(['node','-e',js,str(T),str(world)],check=True)
source=out/'source.sqlite3'; frozen_copy(brain.store.path,source)
with sqlite3.connect(source) as db:
 db.execute("CREATE TABLE minimus_native_sources(source_id TEXT PRIMARY KEY NOT NULL,source_type TEXT NOT NULL,key_hex TEXT NOT NULL)")
 db.execute("INSERT INTO minimus_native_sources VALUES('small-tower','world',?)",('33'*32,))
pack=out/'start.minp';pack.write_bytes(envelope(brain.neural,brain.neural_path.read_bytes(),ACTIONS))
db=out/'native.sqlite3';key=out/'source.key';key.write_text('33'*32);key.chmod(0o600)
exe=W/'build-tworpt/minimus-lifecycle'
def native(*args):return json.loads(subprocess.check_output([str(exe),*map(str,args)],text=True))
native('init-certified-quiet',db,source,pack,hashlib.sha256(pack.read_bytes()).hexdigest(),native('certified-quiet-source-digest',source)['custody_sha256'])
cmd=['node',str(W/'tower_provider/tower_lifecycle.js'),str(T),str(world),epoch,str(db),str(exe),str(key),'reserve']
p=subprocess.run(cmd,capture_output=True,text=True)
assert p.returncode==0,p.stderr
for i in range(20):
 pending=json.loads(p.stdout)['pending']; print(i,pending,flush=True)
 if pending['choice']=='converse':break
 done=subprocess.run(cmd[:-1]+['cycle'],capture_output=True,text=True)
 assert done.returncode==0,done.stderr
 print('completed',json.loads(done.stdout)['selected'],flush=True)
 subprocess.run(['node','-e',js,str(T),str(world)],check=True)
 p=subprocess.run(cmd,capture_output=True,text=True)
 assert p.returncode==0,p.stderr
else: raise AssertionError('no converse')
