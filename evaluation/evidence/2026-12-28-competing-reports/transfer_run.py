import json,pathlib,sys,collections
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_report_revision import ReportRevisionVisit
from pach_competing_reports import CompetingReportsVisit
cases=json.loads((p/'transfer.json').read_text())
out=[]
for name,seq in cases.items():
 for cls in (ReportRevisionVisit,CompetingReportsVisit):
  v=cls(Individual(),name);rows=[]
  for q in seq:
   r,t=v.turn(q);t.pop('elapsed_ms',None);rows.append({'input':q,'reply':r,'trace':t})
  out.append({'case':name,'arm':cls.__name__,'rows':rows})
(p/'transfer-results.jsonl').write_text('\n'.join(json.dumps(x) for x in out)+'\n')
for arm in ('ReportRevisionVisit','CompetingReportsVisit'):
 for k in ('transfer','negative'):
  subset=[o for o in out if o['arm']==arm and '-'+k+'-' in o['case']]
  print(arm,k,sum(any(r['trace']['route']=='competing_report' for r in o['rows']) for o in subset),len(subset))
