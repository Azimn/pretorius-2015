import json,unittest
from pathlib import Path
from pach import Individual
from pach_judgment_uptake import JudgmentUptakeVisit,uptake_intent
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-judgment-uptake/cases.json').read_text())
class JudgmentUptakeTest(unittest.TestCase):
    def test_intents(self):
        for text,kind in [('I shall look for that information.','intention'),
                          ('I cannot obtain that evidence.','unavailable'),
                          ('I shall not investigate that further.','declined'),
                          ('I already have that evidence.','reported_possession')]:
            self.assertEqual(uptake_intent(text),kind)
    def test_abstains(self):
        for text in ['He shall look for that information.', '"I shall seek the proof."',
                     'I shall seek the proof. Fetch a chair.', 'I shall look for the gardener.',
                     'Shall I seek the proof?', 'The notes say that the needle moved.',
                     'I shall not seek that proof.', 'I have no proof.']:
            self.assertIsNone(uptake_intent(text),text)
    def test_binding(self):
        shared=Individual()
        a,b=JudgmentUptakeVisit(shared,'a'),JudgmentUptakeVisit(shared,'b')
        for q in CASES['0-eye-intent'][:-1]:
            _,t=a.turn(q)
        self.assertEqual(t['route'],'detail_judgment')
        self.assertNotEqual(b.turn('I shall look for that information.')[1]['route'],'judgment_uptake')
        line,t=a.turn('I shall look for that information.')
        self.assertEqual(t['route'],'judgment_uptake')
        self.assertEqual(a.history[-1][1],line)
        for flag in ('commitment_created','verified_fact','evidence_received','document_inspected','assent_inferred'):
            self.assertIs(t[flag],False)
        self.assertNotEqual(a.turn('I shall look for that information.')[1]['route'],'judgment_uptake')
    def test_expiry(self):
        a=JudgmentUptakeVisit(Individual(),'a')
        for q in CASES['0-eye-expired']:
            _,t=a.turn(q)
        self.assertNotEqual(t['route'],'judgment_uptake')
