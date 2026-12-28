import json,unittest
from pathlib import Path
from pach import Individual
from pach_source_dependence import SourceDependenceVisit
P=Path(__file__).parent/'evaluation/evidence/2026-12-28-source-dependence'
class SourceDependenceTests(unittest.TestCase):
 def test_frozen(self):
  for name,seq in json.loads((P/'cases.json').read_text()).items():
   v=SourceDependenceVisit(Individual(),name);routes=[]
   for q in seq:
    r,t=v.turn(q)
    if t['route'].startswith('source_relationship'):
     routes.append(t['route'])
     self.assertFalse(any(t[k] for k in ('independence_verified','verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved')))
     self.assertEqual(v.history[t['relation_turn']-1][0],t['relationship_statement'])
     self.assertLess(t['first_report_turn'],t['competing_report_turn'])
   self.assertEqual(routes,['source_relationship','source_relationship_verification'] if '-positive-' in name else [],name)
 def test_tampering(self):
  seq=json.loads((P/'cases.json').read_text())['0-report-assessment-positive-0']
  for n,route in ((-3,'source_relationship'),(-2,'source_relationship_verification')):
   for action in ('actor','reply','earlier'):
    v=SourceDependenceVisit(Individual(),'visitor')
    for q in seq[:n]:v.turn(q)
    if action=='actor':v.visitor='another'
    else:
     k=-1 if action=='reply' else -3
     v.history[k]=(v.history[k][0],'tampered')
    self.assertNotEqual(v.turn(seq[n])[1]['route'],route,(n,action))
 def test_one_use(self):
  seq=json.loads((P/'cases.json').read_text())['0-report-assessment-positive-0']
  v=SourceDependenceVisit(Individual(),'visitor')
  for q in seq[:-1]:v.turn(q)
  self.assertNotEqual(v.turn(seq[-2])[1]['route'],'source_relationship_verification')
