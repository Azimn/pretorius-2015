import json
from pathlib import Path
import unittest
from pach import Individual
from pach_trade_followthrough import TradeFollowthroughVisit
from pach_trade_inquiry import TradeInquiryVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-trade-inquiry/cases.json").read_text())
class TradeInquiryTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=TradeFollowthroughVisit(Individual(),name),TradeInquiryVisit(Individual(),name)
                n=0
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    self.assertEqual(b.history[-1],(text,br))
                    if bt["route"]=="trade_inquiry":
                        self.assertEqual(bt["inquiry_stage"],n)
                        n+=1
                        self.assertEqual(at["route"],"repair")
                        self.assertEqual(bt["calls"],0)
                        self.assertFalse(bt["verified_fact"])
                        self.assertFalse(bt["commitment_created"])
                    elif ar!=br:
                        self.assertEqual((at["route"],bt["route"]),("repair","repair"))
                        self.assertTrue(name.endswith(("-repeat","-second-interrupted")) and n==1)
                self.assertEqual(n,2 if "-" not in name or name.endswith("-variant")
                    else 1 if name.endswith(("-single","-repeat","-second-interrupted")) else 0)
    def test_binding_mutations(self):
        for name in ("binder","optics","garden","spines"):
            for stage in (0,1):
                for mutation in ("visitor","pair","length","fresh"):
                    with self.subTest(name=name,stage=stage,mutation=mutation):
                        v=TradeInquiryVisit(Individual(),"visitor")
                        turns=CASES[name]
                        prefix=turns[:4+stage]
                        for t in prefix:v.turn(t)
                        if mutation=="visitor":v.visitor="other"
                        elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                        elif mutation=="length":v.history.insert(0,("extra","turn"))
                        else:v=TradeInquiryVisit(Individual(),"visitor")
                        self.assertNotEqual(v.turn(turns[4+stage])[1]["route"],"trade_inquiry")
