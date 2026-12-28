"""Unretuned transfer, with new surface forms and rejection controls."""
import json,pathlib,sys,collections
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_source_correction import SourceCorrectionVisit
from pach_report_revision import ReportRevisionVisit
cases=json.loads((p/'cases.json').read_text())
out=[]
for i in range(6):
 s=cases[f'{i}-report-threshold-positive-counter']
 for kind,prefix,tail in [
   ('positive','Correction: ','Is that actually established?'),
   ('positive','I must correct my report: ','Are you relying on my account?'),
   ('positive','I was mistaken: ','Are you relying on my account?'),
   ('negative','He said, correction: ','Are you relying on my account?'),
   ('negative','Do not accept this correction: ','Are you relying on my account?')]:
  seq=s[:-4]+[prefix+s[-4].split(': ',1)[1],s[-3],tail]
  obj={'topic':i,'kind':kind,'input':seq,'arms':[]}
  for cls in (SourceCorrectionVisit,ReportRevisionVisit):
   v=cls(Individual(),str(i));rows=[]
   for q in seq:
    r,t=v.turn(q);t.pop('elapsed_ms',None);rows.append({'input':q,'reply':r,'trace':t})
   obj['arms'].append(rows)
  out.append(obj)
(p/'transfer.json').write_text(json.dumps(out,indent=2)+'\n')
for j in range(2):
 for k in ('positive','negative'):
  subset=[o for o in out if o['kind']==k]
  print(j,k,sum(o['arms'][j][-3]['trace']['route']=='report_revision' for o in subset),len(subset))
