import json, unittest
from pathlib import Path
from pach import Individual
from pach_inquiry_paraphrase import InquiryParaphraseVisit
from pach_conditional_inquiry import ConditionalInquiryVisit, normalize_conditional
from pach_bounded_rejoinder import select_edge

CASES = json.loads(Path('evaluation/evidence/2026-12-25-conditional-inquiry/cases.json').read_text())
class TestConditionalInquiry(unittest.TestCase):
    def test_frozen_pairs(self):
        repairs=0
        for name,turns in CASES.items():
            a,b=InquiryParaphraseVisit(Individual(),name),ConditionalInquiryVisit(Individual(),name)
            for text in turns:
                ar,at=a.turn(text);br,bt=b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                if ar!=br:
                    repairs+=1
                    self.assertIn(name.split('-')[-1],('happens','happen','supposing','suppose'))
                    self.assertEqual(at['route'],'repair')
                    self.assertIn(bt['route'],('art_print_inquiry','trade_inquiry'))
                    self.assertEqual(bt['calls'],0)
                    self.assertFalse(bt['verified_fact'])
                    self.assertFalse(bt['commitment_created'])
                else:
                    at.pop('elapsed_ms',None);bt.pop('elapsed_ms',None)
                    self.assertEqual(at,bt)
        self.assertEqual(repairs,10)
    def test_custody_and_ambiguity(self):
        raw='What would happen if the cutting dies?';key=('a','b',0);before=('visitor',1)
        e=(r'what if the cutting dies','reply',None)
        dup=(r'what if the cutting .+','second',None)
        for pending,binding,history,edges,calls in [
            ((before,key,'origin'),before,[(raw,'repair')],(e,dup),0),
            ((before,key,'origin'),('other',1),[(raw,'repair')],(e,),0),
            ((before,key,'origin'),before,[(raw,'another')],(e,),0),
            ((before,key,'origin'),before,[(raw,'repair')],(e,),1),
            (None,before,[(raw,'repair')],(e,),0)]:
            trace={'route':'repair','calls':calls}
            self.assertIsNone(select_edge(pending,binding,raw,'repair',trace,history,{key:edges},normalizer=normalize_conditional))
        self.assertEqual(normalize_conditional('What happens if the cutting does not die'),'what if the cutting does not die')
        self.assertIsNone(normalize_conditional('What happened when the cutting died'))
