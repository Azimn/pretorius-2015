import json,unittest
from pathlib import Path
from pach import Individual
from pach_art_print_inquiry import ArtPrintInquiryVisit
from pach_trade_inquiry import TradeInquiryBranchesVisit

CASES=json.loads(Path('evaluation/evidence/2026-12-25-art-print-inquiry/cases.json').read_text())
class TestArtPrintInquiry(unittest.TestCase):
    def test_matched_and_guards(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=TradeInquiryBranchesVisit(Individual(),name),ArtPrintInquiryVisit(Individual(),name)
                n=0
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    self.assertEqual(b.history[-1],(text,br))
                    if bt['route']=='art_print_inquiry':
                        n+=1
                        self.assertEqual(at['route'],'repair')
                        self.assertEqual(bt['calls'],0)
                        self.assertFalse(bt['verified_fact'])
                        self.assertFalse(bt['commitment_created'])
                    elif ar!=br:
                        self.assertTrue(name.endswith('-repeat') and n==1)
                        self.assertEqual((at['route'],bt['route']),('repair','repair'))
                self.assertEqual(n,1 if name.endswith('-repeat') or len(name.split('-'))==2 else 0)
    def test_bound_to_actual_prior(self):
        for name in ('petal-0','shadow-0','type-0'):
            for mut in ('visitor','length','pair','fresh'):
                with self.subTest(name=name,mutation=mut):
                    v=ArtPrintInquiryVisit(Individual(),'visitor')
                    for t in CASES[name][:-1]:v.turn(t)
                    if mut=='visitor':v.visitor='different'
                    elif mut=='length':v.history.insert(0,('other','turn'))
                    elif mut=='pair':v.history[-1]=('other','reply')
                    else:v=ArtPrintInquiryVisit(Individual(),'visitor')
                    self.assertNotEqual(v.turn(CASES[name][-1])[1]['route'],'art_print_inquiry')
