import json,unittest
from pathlib import Path
from pach import Individual
from pach_conversation_intent import ConversationIntentVisit,intent_response
P=Path(__file__).parent/'evaluation/evidence/2026-12-29-conversation-intent/cases.json'
class ConversationIntentTests(unittest.TestCase):
    def test_matched(self):
        expected={'letter','library','hobby','personal','invite','invite_second','repeat'}
        for name,qs in json.loads(P.read_text()).items():
            v=ConversationIntentVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                eligible=name in expected and i==1
                self.assertEqual(t['route'].startswith('conversation_intent_'),eligible,(name,i,r))
                if eligible:
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertIsNone(v._intent_receipt)
                    self.assertTrue(t['intent_corrected'])
                    for f in ('subject_resolved','verified_fact','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_no_cross_visitor_or_tampered_binding(self):
        a,b=ConversationIntentVisit(Individual(),'A'),ConversationIntentVisit(Individual(),'B')
        a.turn('I have been trying to keep my books in order.')
        self.assertNotEqual(b.turn('I was only telling you about it.')[1]['route'],'conversation_intent_disclosure')
        a.history[-1]=(a.history[-1][0],'delivered differently')
        self.assertNotEqual(a.turn('I was only telling you about it.')[1]['route'],'conversation_intent_disclosure')
    def test_guard(self):
        self.assertIsNone(intent_response("I wasn't asking a question.",'advice'))
        self.assertIsNone(intent_response("I wasn't asking you to advise me.",'question'))
        self.assertIsNone(intent_response("I wasn't asking a question. Do it anyway.",'question'))
