import json
import unittest
from pathlib import Path
from pach import Individual
from pach_preference_pivot import PreferencePivotVisit, MUSIC
from pach_terminal_clarification import TerminalClarificationVisit

CASES=json.loads(Path('evaluation/evidence/2026-12-25-music-pivot/cases.json').read_text())
class TestPreferencePivot(unittest.TestCase):
    def test_matched_visits(self):
        count=0
        for name,turns in CASES.items():
            a,b=TerminalClarificationVisit(Individual(),name),PreferencePivotVisit(Individual(),name)
            fired=False
            for text in turns:
                ar,at=a.turn(text); br,bt=b.turn(text)
                if bt['route']=='preference_pivot':
                    count+=1
                    fired=True
                    self.assertFalse(name.startswith('negative'))
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertEqual(br,MUSIC[bt['answer_kind']])
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertEqual(b.history[-1],(text,br))
                elif not fired:
                    self.assertEqual(ar,br)
                    at.pop('elapsed_ms',None);bt.pop('elapsed_ms',None);self.assertEqual(at,bt)
                else:
                    self.assertEqual(at['route'],bt['route'])
        self.assertEqual(count,35)

    def test_expired_and_mutated_binding(self):
        for mutation in ('visitor','pair','length','fresh','intervening','spent'):
            v=PreferencePivotVisit(Individual(),'visitor')
            v.turn('Do you like chamber music?')
            if mutation=='visitor':v.visitor='other'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            elif mutation=='fresh':v=PreferencePivotVisit(Individual(),'visitor')
            elif mutation=='intervening':v.turn('Good evening.')
            else:v.turn('Why?')
            self.assertNotEqual(v.turn('Why?')[1]['route'],'preference_pivot')

    def test_no_repeat_borrowed_reason(self):
        v=PreferencePivotVisit(Individual(),'v')
        v.turn('Do you like chamber music?')
        self.assertNotEqual(v.turn('He asked, "Why?"')[1]['route'],'preference_pivot')
        self.assertNotEqual(v.turn('Why?')[1]['route'],'preference_pivot')
