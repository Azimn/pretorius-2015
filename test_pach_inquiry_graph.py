import unittest,json
from pathlib import Path
from pach import Individual
from pach_trade_inquiry import TradeInquiryVisit,TradeInquiryBranchesVisit
from pach_bounded_rejoinder import select_edge
CASES=json.loads(Path('evaluation/evidence/2026-12-25-inquiry-graph/cases.json').read_text())
class TestGraph(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=TradeInquiryVisit(Individual(),name),TradeInquiryBranchesVisit(Individual(),name)
                n=0
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    self.assertEqual(b.history[-1],(text,br))
                    if bt.get('inquiry_stage')==2:
                        n+=1;self.assertEqual(at['route'],'repair')
                        self.assertEqual(bt['calls'],0);self.assertFalse(bt['commitment_created'])
                    elif ar!=br:
                        self.assertTrue(name.endswith('-repeat') and n==1)
                        self.assertEqual((at['route'],bt['route']),('repair','repair'))
                self.assertEqual(n,1 if ('-valid-' in name or name.endswith('-repeat')) and name!='garden-valid-3' else 0)
                if name=='garden-valid-3': self.assertEqual((at['route'],bt['route']),('opinion500','opinion500'))
    def test_guard(self):
        key=('x','y',2); prior=('visitor',5,('prior','reply'));pending=(prior,key,'source')
        valid=('What next?','repair');trace={'route':'repair','calls':0}
        ed=(r'what next','answer',None)
        self.assertEqual(select_edge(pending,prior,*valid,trace,[valid],{key:(ed,)}),(key,'source',ed))
        for t,h,g in (({'route':'fact','calls':0},[valid],{key:(ed,)}),({'route':'repair','calls':1},[valid],{key:(ed,)}),(trace,[('wrong','reply')],{key:(ed,)}),(trace,[valid],{key:(ed,ed)})):
            self.assertIsNone(select_edge(pending,prior,*valid,t,h,g))
    def test_custody(self):
        for name in ('binder','optics','garden','spines'):
            turns=CASES[name+'-valid-0']
            for mut in ('visitor','length','pair','fresh'):
                v=TradeInquiryBranchesVisit(Individual(),'visitor')
                for t in turns[:-1]:v.turn(t)
                if mut=='visitor':v.visitor='different'
                elif mut=='length':v.history.insert(0,('extra','turn'))
                elif mut=='pair':v.history[-1]=('other','reply')
                else:v=TradeInquiryBranchesVisit(Individual(),'visitor')
                self.assertNotEqual(v.turn(turns[-1])[1].get('inquiry_stage'),2)
