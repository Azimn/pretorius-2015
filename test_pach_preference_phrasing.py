import json, unittest
from pathlib import Path
from pach import Individual
from pach_preference_general import PreferenceGeneralVisit, BANK
from pach_preference_phrasing import PreferencePhrasingVisit

CASES=json.loads(Path('evaluation/evidence/2026-12-26-preference-phrasing/cases.json').read_text())
class PreferencePhrasingTest(unittest.TestCase):
    def test_frozen_visits(self):
        count=0
        for name,turns in CASES.items():
            a,b=PreferenceGeneralVisit(Individual(),name),PreferencePhrasingVisit(Individual(),name)
            got=[]
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                if bt['route'] in ('preference_phrasing','preference_general'):
                    got.append(i);count+=1
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertEqual(br,BANK[bt['subject']][bt['answer_kind']])
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertEqual(b.history[-1],(text,br))
                else:
                    self.assertEqual(at['route'],bt['route'])
            expected = ([2] if name=='negative_interruption' else [2,3] if name=='negative_repeat'
                        else [] if name.startswith('negative') else [2,3,4])
            self.assertEqual(got,expected,name)
        self.assertEqual(count,39)
    def test_no_stale_followthrough(self):
        for mutation in ('visitor','pair','length','fresh','intervening'):
            v=PreferencePhrasingVisit(Individual(),'visitor')
            v.turn('Have you a favourite colour?')
            if mutation=='visitor':v.visitor='other'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            elif mutation=='fresh':v=PreferencePhrasingVisit(Individual(),'visitor')
            else:v.turn('Good evening.')
            self.assertEqual(v.turn('Why?')[1]['route'],'repair')
    def test_named_dislike_does_not_reuse_positive_reason(self):
        v=PreferencePhrasingVisit(Individual(),'visitor')
        self.assertEqual(v.turn('What kind of tea do you dislike?')[1]['route'],'preference_phrasing')
        self.assertEqual(v.turn('Why?')[1]['route'],'repair')
