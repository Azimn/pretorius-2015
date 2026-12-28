import glob,json,subprocess,sys,tempfile
from pathlib import Path
modes=['hybrid-integrated-evidence-detail-offline','hybrid-integrated-judgment-uptake-offline']
n=0; skipped=[]; changes=[]
for case in sorted(glob.glob('evaluation/evidence/*/cases.json')+glob.glob('evaluation/evidence/*/probes.json')+glob.glob('evaluation/evidence/*/ack_cases.json')+glob.glob('evaluation/evidence/*/transfer.json')):
 if "/2026-12-28-evidence-detail/" in case: continue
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
  assert len(rows[0])==len(rows[1])
  n+=len(rows[0])
  for a,b in zip(*rows):
   if a!=b: changes.append({"fixture":case,"before":a,"after":b})
print(json.dumps({"total":n,"unchanged":n-len(changes),"skipped":skipped,"changes":changes},indent=2))
