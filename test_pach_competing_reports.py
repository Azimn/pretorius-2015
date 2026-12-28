import json,unittest
from pathlib import Path
from pach import Individual
from pach_report_revision import ReportRevisionVisit
from pach_competing_reports import CompetingReportsVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-competing-reports/cases.json').read_text())
class CompetingReportsTests(unittest.TestCase):
 def test_frozen_pairs(self):
  for name,seq in CASES.items():
   a,b=ReportRevisionVisit(Individual(),name),CompetingReportsVisit(Individual(),name)
   changed=[]
   for q in seq:
    x,t=a.turn(q);y,u=b.turn(q)
    t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
    if (x,t)==(y,u):continue
    self.assertEqual(t['route'],'repair')
    if u['route']=='repair':continue
    changed.append(u['route'])
    self.assertEqual(b.history[u['first_report_turn']-1][0],u['first_report'])
    self.assertIn(u['competing_report'],b.history[u['competing_report_turn']-1][0])
    self.assertNotEqual(u['first_kind'],u['competing_kind'])
    self.assertFalse(any(u[k] for k in ('independence_verified','verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved')))
   expected=['competing_report','competing_choice','competing_verification'] if '-positive-' in name else ['competing_report'] if '-ambiguous' in name else []
   self.assertEqual(changed,expected,name)
 def test_actor_interruption_and_tamper(self):
  for stage in ('assessment','source','threshold'):
   seq=CASES[f'0-report-{stage}-positive-0']
   for target in ('actor','anchor','report'):
    v=CompetingReportsVisit(Individual(),'visitor')
    for q in seq[:-4]:v.turn(q)
    if stage=='assessment':anchor,view=v._source_status
    elif stage=='source':anchor,_,view=v._threshold
    else:_,anchor,_,_,view=v._after_threshold
    if target=='actor':v.visitor='different'
    else:
     n=anchor[1]-1 if target=='anchor' else view[1][0][1]-1
     v.history[n]=(v.history[n][0],'altered reply')
    self.assertNotEqual(v.turn(seq[-4])[1]['route'],'competing_report')
 def test_followup_requires_exact_delivery(self):
  seq=CASES['0-report-threshold-positive-0']
  for n,route in ((-3,'competing_choice'),(-2,'competing_verification')):
   v=CompetingReportsVisit(Individual(),'v')
   for q in seq[:n]:v.turn(q)
   v.history[-1]=(v.history[-1][0],'altered reply')
   self.assertNotEqual(v.turn(seq[n])[1]['route'],route)
 def test_transfer(self):
  rows=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-competing-reports/transfer.json').read_text())
  for name,seq in rows.items():
   v=CompetingReportsVisit(Individual(),name);routes=[v.turn(q)[1]['route'] for q in seq]
   if '-transfer-' in name:self.assertEqual(routes[-3:],['competing_report','competing_choice','competing_verification'],name)
   else:self.assertFalse(any(r.startswith('competing_') for r in routes),name)
