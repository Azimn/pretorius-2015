import json,pathlib,unittest
from pach import Individual
from pach_return_phrasing import ReturnPhrasingVisit
from pach_ordinary_reason import OrdinaryReasonVisit,asks_reason
from pach_opinion_reason import REASONS
P=pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-ordinary-reason'
CASES=json.loads((P/'cases.json').read_text())
EXPECTED=json.loads((P/'expected.json').read_text())
class OrdinaryReasonTests(unittest.TestCase):
    def test_frozen_dialogues(self):
        count=challenge=proof=0
        for name,turns in CASES.items():
            a,b=ReturnPhrasingVisit(Individual(),name),OrdinaryReasonVisit(Individual(),name)
            e=EXPECTED[name]
            for i,q in enumerate(turns):
                x,t=a.turn(q);y,u=b.turn(q)
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if e['reason_index']==i:
                    self.assertEqual(t['route'],'repair')
                    self.assertEqual(u['route'],'opinion_reason')
                    self.assertEqual(y,REASONS[e['topic']])
                    self.assertEqual(u['basis_reply'],b.history[-2][1])
                    self.assertTrue(all(not u[k] for k in ('verified_fact','durable_preference','commitment_created','assent_inferred')))
                    count+=1
                elif e['reason_index'] is None or i<e['reason_index']:
                    self.assertEqual((x,t),(y,u),(name,q))
                if u['route']=='opinion_challenge' and e['topic']:challenge+=1
                if u['route']=='challenge_evidence' and e['topic']:proof+=1
                self.assertEqual((q,y),b.history[-1])
                self.assertEqual(u['calls'],0)
        self.assertEqual(count,120);self.assertEqual(challenge,50);self.assertEqual(proof,50)
    def test_repetition_and_cross_visitor(self):
        v=OrdinaryReasonVisit(Individual(),'A')
        q="What do you think of gin before breakfast?"
        r="Could you explain the reasoning behind that?"
        v.turn(q);self.assertEqual(v.turn(r)[1]['route'],'opinion_reason')
        self.assertNotEqual(v.turn(r)[1]['route'],'opinion_reason')
        w=OrdinaryReasonVisit(Individual(),'B')
        self.assertNotEqual(w.turn(r)[1]['route'],'opinion_reason')
    def test_exact_receipt(self):
        for ack in (False,True):
            v=OrdinaryReasonVisit(Individual(),'A');v.turn('What do you think of gin before breakfast?')
            if ack:v.turn('I see your point.')
            v.history[-1]=('replaced','not delivered')
            self.assertNotEqual(v.turn("What's the reason for that opinion?")[1]['route'],'opinion_reason')
    def test_parser_guards(self):
        for q in ("I do not quite follow your reasoning.","Would you explain the reasoning behind that?","What is the reason for that opinion?"):
            self.assertTrue(asks_reason(q))
        for q in ('"What is the reason for that opinion?"','Do not explain the reasoning behind that.','What is the reason for that opinion? What else?','Why does my brother say that?','What is your reason for ignoring me?'):
            self.assertFalse(asks_reason(q))
