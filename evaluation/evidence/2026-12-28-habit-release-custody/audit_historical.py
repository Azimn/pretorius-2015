import collections,json,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parents[2]))
from pach import Individual
from pach_criteria_verification import CriteriaVerificationVisit
from pach_habit_release_custody import HabitReleaseCustodyVisit
r=json.loads((p/'historical.json').read_text())
groups=collections.defaultdict(set)
for source,name,q,a,b in r['changed']:groups[source].add(name)
rows=[];counts=collections.Counter()
for source,names in groups.items():
 cases=json.loads((p.parent/source).read_text())
 for name in sorted(names):
  a,b=CriteriaVerificationVisit(Individual(),name),HabitReleaseCustodyVisit(Individual(),name)
  for q in cases[name]:
   x,t=a.turn(q);y,u=b.turn(q);t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
   if (x,t)==(y,u):continue
   counts[t['route']+' -> '+u['route']]+=1
   assert t['calls']==u['calls']==0
   if u.get('testimony_release_custody') or u['route'] in ('testimony_reentry','reopened_testimony_threshold','reopened_testimony_verification','criteria_then_verification'):
    assert all(not u[k] for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred'))
   elif t['route']==u['route']=='repair':pass
   else:raise AssertionError((source,name,q,t,u))
   if q.startswith(('She asked:', 'If you have established')):assert u['route']=='repair'
   rows.append(dict(source=source,case=name,input=q,before=x,after=y,before_trace=t,after_trace=u))
assert len(rows)==len(r['changed'])
(p/'historical-audit.jsonl').write_text('\n'.join(json.dumps(x) for x in rows)+'\n')
(p/'historical-metrics.json').write_text(json.dumps(dict(turns=r['turns'],exact=r['turns']-len(rows),routes=counts,skipped=r['skipped']),indent=2)+'\n')
print(counts)
