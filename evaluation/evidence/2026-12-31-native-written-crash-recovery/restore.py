"""Explicit restoration of the exact original moved in the missing-sink fixture."""
import pathlib,subprocess,sqlite3,json
r=pathlib.Path('/tmp/nativerun');d=r/'hosttest/crashes/missing-candidate';w=r/'native/research/minimus/runtime'
db=d/'native.sqlite3';world=d/'world.json'
receipt=json.loads((d/'receipt.json').read_text());assert receipt['passed']
policy=receipt['crash']['state']['files'][0].removesuffix('.txt')
sink=pathlib.Path(str(db)+'.written-transcript')/(policy+'.txt')
assert not sink.exists()
original=d/'removed-original.txt';assert original.read_text()==receipt['crash']['state']['sink']
original.rename(sink)
p=subprocess.run(['node',str(w/'tower_provider/tower_lifecycle.js'),str(r/'tower'),str(world),'minimus-host-recovery',str(db),str(w/'build-tworpt/minimus-lifecycle'),str(d/'source.key'),'cycle'],text=True,capture_output=True,timeout=180)
with sqlite3.connect(db) as c:
 count=c.execute("SELECT count(*) FROM memories WHERE source=?",('local-emission:tower-conversation:'+policy,)).fetchone()[0]
assert p.returncode==0 and json.loads(p.stdout)['terminal'] and count==1 and sink.stat().st_ino==receipt['crash']['state']['inode']
print(json.dumps({'restored_exact_inode':True,'self_heard':count,'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr}))
