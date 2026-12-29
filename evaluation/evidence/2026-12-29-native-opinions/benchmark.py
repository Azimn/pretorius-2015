from pathlib import Path
import json,sys,time,statistics,platform
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]))
from pach_opinions500 import lookup,BANK
from run import load,run
lib=load(sys.argv[1]);rows=[r for r in json.loads((p/'native_cases.json').read_text()) if r['kind']=='direct' and r['expected']]
def python(r):
    h=lookup(r['input']);return dict(id=BANK[h[0]].id,speech=BANK[h[0]].speech) if h else dict(id=None,speech=None)
def native(r):return run(lib,r)
measure={}
for label,fn in [('python_lookup',python),('native_ctypes',native)]:
    runs=[]
    for i in range(5):
        start=time.process_time_ns()
        for j in range(10):
            for row in rows:fn(row)
        runs.append((time.process_time_ns()-start)/1000/(10*len(rows)))
    measure[label]=dict(cpu_us_per_call=runs,median=statistics.median(runs))
print(json.dumps(dict(platform=platform.platform(),rows_per_repeat=len(rows)*10,measure=measure,note='Lookup and returned ID/speech only; ctypes overhead included; not full visitor runtime or memory budget. Modern host.'),indent=2))
