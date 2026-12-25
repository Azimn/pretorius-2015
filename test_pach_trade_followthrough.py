import json
from pathlib import Path
import unittest
from pach import Individual
from pach_trade_reciprocal import TradeReciprocalVisit
from pach_trade_followthrough import TradeFollowthroughVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-trade-followthrough/cases.json").read_text())
ELIGIBLE = {k+s for k in ("binder","optics","garden","spines") for s in ("","-variant","-repeat")}

class TradeFollowthroughTests(unittest.TestCase):
    def test_paired(self):
        for name, turns in CASES.items():
            with self.subTest(name=name):
                a,b=TradeReciprocalVisit(Individual(),name),TradeFollowthroughVisit(Individual(),name)
                n=0
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    self.assertEqual(b.history[-1],(text,br))
                    if bt["route"]=="trade_followthrough":
                        n+=1
                        self.assertEqual(at["route"],"repair")
                        self.assertEqual(bt["calls"],0)
                        self.assertFalse(bt["verified_fact"])
                        self.assertFalse(bt["commitment_created"])
                    elif ar!=br:
                        self.assertEqual((at["route"],bt["route"]),("repair","repair"))
                        self.assertTrue(name.endswith("-repeat") and n==1)
                self.assertEqual(n,int(name in ELIGIBLE))
    def test_binding_mutations(self):
        for name in ("binder","optics","garden","spines"):
            for mutation in ("visitor","pair","length","fresh"):
                with self.subTest(name=name,mutation=mutation):
                    v=TradeFollowthroughVisit(Individual(),"visitor")
                    for t in CASES[name][:-1]:v.turn(t)
                    if mutation=="visitor":v.visitor="other"
                    elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                    elif mutation=="length":v.history.insert(0,("extra","turn"))
                    else:v=TradeFollowthroughVisit(Individual(),"visitor")
                    self.assertNotEqual(v.turn(CASES[name][-1])[1]["route"],"trade_followthrough")
