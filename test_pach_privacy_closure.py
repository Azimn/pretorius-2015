import json
import unittest
from pathlib import Path
from pach import Individual
from pach_quiet_company import QuietCompanyVisit
from pach_privacy_closure import PrivacyClosureVisit, privacy_move

class PrivacyClosureTests(unittest.TestCase):
    def test_frozen_cases(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-privacy-closure/cases.json').read_text())
        for name, inputs in cases.items():
            a,b=QuietCompanyVisit(Individual(),name),PrivacyClosureVisit(Individual(),name)
            for i,q in enumerate(inputs):
                x,t=a.turn(q); y,u=b.turn(q)
                if (name.startswith('privacy') and i in (2,3)) or (name=='new_subject' and i==2):
                    self.assertEqual(u['route'],'privacy_closure_'+str(i-1))
                    self.assertNotIn('?',y)
                    self.assertFalse(u['verified_fact'])
                    self.assertFalse(u['commitment_created'])
                elif name=='new_subject' and i==4:
                    self.assertEqual(u['route'],'repair')
                else:
                    t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                    self.assertEqual((x,t),(y,u),(name,i))
    def test_scope_and_exhaustion(self):
        a,b=PrivacyClosureVisit(Individual(),'A'),PrivacyClosureVisit(Individual(),'B')
        a.turn('I should like a little silence.')
        a.turn('I am not ill, merely tired.')
        self.assertEqual(b.turn('I would rather not go into it.')[1]['route'],'repair')
        self.assertEqual(a.turn('I would rather not go into it.')[1]['route'],'privacy_closure_1')
        self.assertEqual(a.turn('I cannot tell you any more about it.')[1]['route'],'privacy_closure_2')
        self.assertEqual(a.turn('I would prefer to keep that to myself.')[1]['route'],'repair')
    def test_guards(self):
        for q in ('I would prefer to keep that to myself?', '"I would prefer to keep that to myself."', 'I would prefer to keep that to myself. Why?', 'I would prefer to keep the evidence to myself.'):
            self.assertFalse(privacy_move(q,1))
        self.assertFalse(privacy_move("I'm not sure I can tell you more about that.",1))
