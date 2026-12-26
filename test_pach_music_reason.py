import json, unittest
from pathlib import Path
from pach import Individual
from pach_music_response import MusicResponseVisit
from pach_music_reason import MusicReasonVisit
CASES=json.loads(Path('evaluation/evidence/2026-12-26-music-reason/cases.json').read_text())
class TestMusicReason(unittest.TestCase):
    def test_cases(self):
        count=0
        for name,turns in CASES.items():
            a,b=MusicResponseVisit(Individual(),name),MusicReasonVisit(Individual(),name)
            fired=False
            for text in turns:
                ar,at=a.turn(text); br,bt=b.turn(text)
                if bt['route']=='music_reason':
                    self.assertFalse(fired)
                    fired=True;count+=1
                    self.assertFalse(name.startswith('negative'))
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertEqual(b.history[-1],(text,br))
                elif not fired:
                    at.pop('elapsed_ms',None);bt.pop('elapsed_ms',None)
                    self.assertEqual((ar,at),(br,bt))
                else:self.assertEqual(at['route'],bt['route'])
        self.assertEqual(count,6)
    def test_exact_binding(self):
        for mutation in ('visitor','pair','length','fresh','intervening'):
            v=MusicReasonVisit(Individual(),'v')
            v.turn('Do you like chamber music?')
            v.turn('I prefer a full orchestra.')
            if mutation=='visitor':v.visitor='other'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            elif mutation=='fresh':v=MusicReasonVisit(Individual(),'v')
            else:v.turn('Good evening.')
            self.assertNotEqual(v.turn('Why do you prefer chamber music?')[1]['route'],'music_reason')
