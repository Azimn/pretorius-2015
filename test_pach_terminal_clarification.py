import json,unittest
from pathlib import Path
from pach import Individual
from pach_conditional_inquiry import ConditionalInquiryVisit
from pach_terminal_clarification import TerminalClarificationVisit
CASES=json.loads(Path('evaluation/evidence/2026-12-25-terminal-clarification/cases.json').read_text())
class TestTerminalClarification(unittest.TestCase):
    def test_matched_cases(self):
        n=0
        for name,turns in CASES.items():
            a,b=ConditionalInquiryVisit(Individual(),name),TerminalClarificationVisit(Individual(),name)
            fired=False
            for text in turns:
                ar,at=a.turn(text);br,bt=b.turn(text)
                if bt['route']=='terminal_clarification':
                    self.assertFalse(fired);fired=True;n+=1
                    self.assertEqual(at['route'],'repair')
                    self.assertEqual(bt['calls'],0)
                    self.assertNotEqual(br,bt['basis_reply'])
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                    self.assertTrue(any(x in name for x in ('repeat','clarify','paraphrase')))
                    self.assertEqual(b.history[-1],(text,br))
                elif not fired:
                    self.assertEqual(ar,br)
                    at.pop('elapsed_ms',None);bt.pop('elapsed_ms',None);self.assertEqual(at,bt)
                else:
                    self.assertEqual(bt['route'],at['route'])
        self.assertEqual(n,18)
    def test_invalid_binding(self):
        for mutation in ('visitor','pair','length','fresh'):
            v=TerminalClarificationVisit(Individual(),'visitor')
            for t in CASES['shadow-repeat'][:-1]:v.turn(t)
            if mutation=='visitor':v.visitor='someone else'
            elif mutation=='pair':v.history[-1]=('different','pair')
            elif mutation=='length':v.history.insert(0,('different','pair'))
            else:v=TerminalClarificationVisit(Individual(),'visitor')
            self.assertNotEqual(v.turn('Would you explain that again?')[1]['route'],'terminal_clarification')
