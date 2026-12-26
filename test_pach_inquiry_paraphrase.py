import json, unittest
from pathlib import Path
from pach import Individual
from pach_art_print_inquiry import ArtPrintInquiryVisit
from pach_inquiry_paraphrase import InquiryParaphraseVisit,normalize_surface
from pach_bounded_rejoinder import select_edge

CASES=json.loads(Path('evaluation/evidence/2026-12-25-inquiry-paraphrase/cases.json').read_text())
class TestInquiryParaphrase(unittest.TestCase):
    def test_matched_frozen(self):
        changed=0
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=ArtPrintInquiryVisit(Individual(),name),InquiryParaphraseVisit(Individual(),name)
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    self.assertEqual(b.history[-1],(text,br))
                    if at['route']==bt['route']:
                        self.assertEqual(ar,br)
                        self.assertNotIn('inquiry_normalized',bt)
                    else:
                        changed+=1
                        self.assertIn('-novel-',name)
                        self.assertEqual(at['route'],'repair')
                        self.assertIn(bt['route'],('trade_inquiry','art_print_inquiry'))
                        self.assertIn('inquiry_normalized',bt)
                        self.assertEqual(bt['calls'],0)
                        self.assertFalse(bt['verified_fact'])
                        self.assertFalse(bt['commitment_created'])
        self.assertEqual(changed,16)
    def test_ambiguity_and_original_precedence(self):
        raw='Then would you paint it in daylight?'; key=('a','b',0); before=('visitor',1)
        history=[(raw,'repair')]; pending=(before,key,'original')
        def choose(edges):
            trace={'route':'repair','calls':0}
            result=select_edge(pending,before,raw,'repair',trace,history,{key:edges},normalizer=normalize_surface)
            return result,trace
        edge=(r'would you paint it in daylight','first',None)
        dup=(r'would you .+ daylight','second',None)
        result,trace=choose((edge,dup))
        self.assertIsNone(result);self.assertNotIn('inquiry_normalized',trace)
        literal=(r'then would you paint it in daylight','literal',None)
        result,trace=choose((edge,literal))
        self.assertEqual(result[2],literal);self.assertNotIn('inquiry_normalized',trace)
    def test_custody_and_no_semantic_deletion(self):
        for name in ('petal-novel-0','binder-novel-0','lens-novel-0','garden-novel-0'):
            for mutation in ('visitor','pair','length','fresh'):
                with self.subTest(name=name,mutation=mutation):
                    v=InquiryParaphraseVisit(Individual(),'visitor')
                    for t in CASES[name][:-1]:v.turn(t)
                    if mutation=='visitor':v.visitor='someone else'
                    elif mutation=='pair':v.history[-1]=('different','pair')
                    elif mutation=='length':v.history.insert(0,('different','pair'))
                    else:v=InquiryParaphraseVisit(Individual(),'visitor')
                    self.assertNotIn('inquiry_normalized',v.turn(CASES[name][-1])[1])
        self.assertIsNone(normalize_surface('Then would you use black then'))
        self.assertEqual(normalize_surface('Would you personally not use black'),'Would you not use black')
        self.assertIsNone(normalize_surface('Would you definitely use black'))
