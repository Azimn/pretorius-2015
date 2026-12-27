import json, unittest
from pathlib import Path
from pach import Individual
from pach_preference_pivot import PreferencePivotVisit
from pach_music_response import MusicResponseVisit
CASES=json.loads(Path('evaluation/evidence/2026-12-25-music-response/cases.json').read_text())
class TestMusicResponse(unittest.TestCase):
    def test_cases(self):
        count=0
        for name,turns in CASES.items():
            a,b=PreferencePivotVisit(Individual(),name),MusicResponseVisit(Individual(),name)
            fires=0
            for text in turns:
                ar,at=a.turn(text); br,bt=b.turn(text)
                if bt['route']=='music_response':
                    count+=1;fires+=1
                    self.assertFalse(name.startswith('negative'))
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertEqual(b.history[-1],(text,br))
                elif not fires:
                    at.pop('elapsed_ms',None);bt.pop('elapsed_ms',None)
                    self.assertEqual((ar,at),(br,bt))
                else:
                    self.assertEqual(at['route'],bt['route'])
            self.assertLessEqual(fires,1)
        self.assertEqual(count,7)
    def test_binding_mutations(self):
        for mutation in ('visitor','pair','length','fresh','intervening'):
            v=MusicResponseVisit(Individual(),'v')
            v.turn('Do you like chamber music?')
            if mutation=='visitor':v.visitor='other'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            elif mutation=='fresh':v=MusicResponseVisit(Individual(),'v')
            else:v.turn('Good evening.')
            self.assertNotEqual(v.turn('I prefer loud music.')[1]['route'],'music_response')
