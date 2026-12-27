import json, unittest
from pathlib import Path
from pach import Individual
from pach_music_reason import MusicReasonVisit
from pach_preference_general import PreferenceGeneralVisit, BANK

CASES=json.loads(Path('evaluation/evidence/2026-12-26-preference-general/cases.json').read_text())
class PreferenceGeneralTest(unittest.TestCase):
    def test_cases(self):
        expected={'books':[1,2],'art':[1,2,4,5],'season':[1,2,3,4],
                  'company':[1,2,3,4],'clothes':[1,2],
                  'negative_interruption':[1],'negative_mismatch':[1]}
        for name,turns in CASES.items():
            a,b=MusicReasonVisit(Individual(),name),PreferenceGeneralVisit(Individual(),name)
            got=[]
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                if bt['route']=='preference_general':
                    got.append(i)
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertEqual(br,BANK[bt['subject']][bt['answer_kind']])
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertEqual(b.history[-1],(text,br))
                else:
                    self.assertEqual(at['route'],bt['route'])
            self.assertEqual(got,expected.get(name,[]),name)
    def test_binding(self):
        for mutation in ('visitor','pair','length','fresh','intervening'):
            v=PreferenceGeneralVisit(Individual(),'visitor')
            v.turn('What kind of tea do you prefer?')
            if mutation=='visitor':v.visitor='other'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            elif mutation=='fresh':v=PreferenceGeneralVisit(Individual(),'visitor')
            else:v.turn('Good evening.')
            self.assertNotEqual(v.turn('Why?')[1]['route'],'preference_general')
