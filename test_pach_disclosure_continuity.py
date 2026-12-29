import json,unittest
from pathlib import Path
from pach import Individual
from pach_disclosure_continuity import DisclosureContinuityVisit,disclosure_move,LINES

DIR=Path(__file__).resolve().parent/'evaluation/evidence/2026-12-29-disclosure-continuity'
class DisclosureContinuityTests(unittest.TestCase):
    def test_frozen(self):
        cases=json.loads((DIR/'cases.json').read_text())
        expected={'novel':['novel','closure'],'routine':['routine'],'surprise':['expectation','closure'],
                  'close_direct':['closure'],'close_valuation':['closure'],'repeated':['novel'],'after_close':['closure']}
        for name,qs in cases.items():
            with self.subTest(name=name):
                v=DisclosureContinuityVisit(Individual(),name);seen=[]
                for q in qs:
                    r,t=v.turn(q)
                    if t['route']=='disclosure_continuity':
                        move=t['discourse_move'];seen.append(move)
                        self.assertEqual(v.history[-1],(q,r));self.assertEqual(r,LINES[move])
                        self.assertEqual(t['original_disclosure'],qs[0]);self.assertEqual(t['calls'],0)
                        self.assertFalse(t['verified_fact']);self.assertFalse(t['relationship_changed'])
                        self.assertFalse(t['commitment_created']);self.assertFalse(t['physical_action'])
                        self.assertEqual(t['discussion_closed'],move=='closure')
                self.assertEqual(seen,expected.get(name,[]))

    def start(self):
        v=DisclosureContinuityVisit(Individual(),'alice')
        v.turn('I spent the morning making sketches.')
        v.turn("I wasn't asking a question.")
        self.assertEqual(v.turn('It was pleasant.')[1]['route'],'social_valuation')
        return v

    def test_custody_and_scope(self):
        v=self.start();v.visitor='bob'
        self.assertNotEqual(v.turn('I had never done it before.')[1]['route'],'disclosure_continuity')
        v=self.start();v.history[-3]=('Changed content',v.history[-3][1])
        self.assertNotEqual(v.turn('I had never done it before.')[1]['route'],'disclosure_continuity')
        v=self.start();v.history[-1]=('It was pleasant.','Not delivered')
        self.assertNotEqual(v.turn('I had never done it before.')[1]['route'],'disclosure_continuity')

    def test_not_staged_repair(self):
        v=self.start()
        self.assertEqual(v.turn('I had never done it before.')[1]['route'],'disclosure_continuity')
        self.assertNotEqual(v.turn("I wasn't asking a question.")[1]['route'],'conversation_intent_disclosure')

    def test_recognizer(self):
        self.assertEqual(disclosure_move('I had not tried that before.'),'novel')
        self.assertEqual(disclosure_move('I do that every year.'),'routine')
        self.assertEqual(disclosure_move('It was nothing like what I expected.'),'expectation')
        self.assertEqual(disclosure_move('Shall we leave that subject?'),'closure')
        for q in ['I had never done it before?', 'My sister does it every day.', 'I do not do it every day.', 'It was not what I expected, and I have a complaint.', 'If I had never done it before.', 'He said "I had never done it before."']:
            self.assertIsNone(disclosure_move(q))
