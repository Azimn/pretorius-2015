import glob,json,subprocess,sys,tempfile
from pathlib import Path
modes=['hybrid-integrated-reflection-retrial-result-offline','hybrid-integrated-label-evidence-offline']
n=0; skipped=[]
for case in sorted(glob.glob('evaluation/evidence/*/cases.json')+glob.glob('evaluation/evidence/*/probes.json')):
 if "label-evidence" in case: continue
 d=json.load(open(case))
 if not isinstance(d,dict) or not all(isinstance(v,list) and all(isinstance(x,str) for x in v) for v in d.values()):
  skipped.append(case);continue
 with tempfile.TemporaryDirectory() as tmp:
  rows=[]
  for i,m in enumerate(modes):
   p=Path(tmp)/str(i)
   subprocess.run([sys.executable,'evaluation/pach_visit.py','--mode',m,'--cases',case,'--output',str(p)],check=True)
   r=[json.loads(l) for l in p.read_text().splitlines()]
   for x in r: x.pop('mode'); x['trace'].pop('elapsed_ms',None)
   rows.append(r)
  assert rows[0]==rows[1],case
  n+=len(rows[0])
print('Unchanged historical CLI turns:',n,'Skipped non CLI fixtures:',skipped)
