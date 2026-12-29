import json,unittest
from pathlib import Path
from pach import Individual
from pach_social_valuation import SocialValuationVisit,valuation_response,LINES

ROOT=Path(__file__).resolve().parent
class SocialValuationTests(unittest.TestCase):
    def test_fixture(self):
        cases=json.loads((ROOT/'evaluation/evidence/2026-12-29-social-valuation/cases.json').read_text())
        wanted={'enjoyment':'enjoyment','tedium':'tedium','interest':'interest','relief':'relief','disappointment':'disappointment','surprise':'surprise','repeated':'enjoyment'}
        for name,qs in cases.items():
            with self.subTest(name=name):
                v=SocialValuationVisit(Individual(),name)
                seen=[]
                for q in qs:
                    reply,trace=v.turn(q)
                    if trace['route']=='social_valuation':
                        seen.append(trace['valuation'])
                        self.assertEqual(reply,LINES[trace['valuation']])
                        self.assertEqual(v.history[-1],(q,reply))
                        self.assertEqual(trace['calls'],0)
                        self.assertFalse(trace['verified_fact'])
                        self.assertFalse(trace['relationship_changed'])
                self.assertEqual(seen,[wanted[name]] if name in wanted else [])
    def test_scope_custody(self):
        v=SocialValuationVisit(Individual(),'alice')
        v.turn('I spent the morning wrapping parcels.')
        v.turn("I wasn't asking a question.")
        v.history[-2]=('Altered disclosure',v.history[-2][1])
        self.assertNotEqual(v.turn('It was pleasant.')[1]['route'],'social_valuation')
        v=SocialValuationVisit(Individual(),'alice')
        v.turn('I spent the morning wrapping parcels.')
        v.turn("I wasn't asking a question.")
        v.visitor='bob'
        self.assertNotEqual(v.turn('It was pleasant.')[1]['route'],'social_valuation')
    def test_not_staged_question(self):
        v=SocialValuationVisit(Individual(),'alice')
        v.turn('I spent the morning wrapping parcels.')
        v.turn("I wasn't asking a question.")
        self.assertEqual(v.turn('It was pleasant.')[1]['route'],'social_valuation')
        self.assertNotEqual(v.turn("I wasn't asking a question.")[1]['route'],'conversation_intent_disclosure')
    def test_paraphrase_and_guard(self):
        self.assertEqual(valuation_response('It struck me as rather agreeable.')[0],'enjoyment')
        self.assertEqual(valuation_response('It was quite amusing.')[0],'amusement')
        for q in ['It was probably a relief.', 'I heard it was pleasant.', 'I found it pleasant?', 'It was pleasant and tiresome.', 'It was not pleasant.', 'If it was pleasant.', 'I found it rather pleasant, but no.']:
            self.assertIsNone(valuation_response(q))
