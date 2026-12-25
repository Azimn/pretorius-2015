import json
from pathlib import Path
import unittest
from pach import Individual
from pach_trade_motives import TradeMotiveVisit
from pach_motive_reciprocal import MotiveReciprocalVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-trade-motives/cases.json").read_text())
RETURNS={"binder","binder-short","binder-variant","optician","optician-short","gardening","gardening-variant","spines","spines-variant","spines-trade","binder-missed","garden-missed","repeat"}
MISSED={"binder-missed","garden-missed"}

class TradeMotivesTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=MotiveReciprocalVisit(Individual(),name),TradeMotiveVisit(Individual(),name)
                routes=[]
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    routes.append(bt["route"])
                    self.assertEqual(b.history[-1],(text,br))
                    if bt["route"] in ("question_return","missed_answer_correction"):
                        self.assertEqual(at["route"],"repair")
                        self.assertEqual(bt["calls"],0)
                        self.assertFalse(bt["verified_fact"])
                        self.assertEqual(bt["answer_source"],"visitor_statement")
                    elif ar!=br:
                        self.assertTrue(any(r in ("question_return","missed_answer_correction") for r in routes[:-1]))
                        self.assertEqual((at["route"],bt["route"]),("repair","repair"))
                    if name not in RETURNS:
                        self.assertEqual(ar,br)
                self.assertEqual(routes.count("question_return"),int(name in RETURNS))
                self.assertEqual(routes.count("missed_answer_correction"),int(name in MISSED))
    def test_binding_mutations(self):
        for phase in (1,2,3):
            for mutation in ("visitor","pair","length","fresh"):
                with self.subTest(phase=phase,mutation=mutation):
                    v=TradeMotiveVisit(Individual(),"Ada")
                    turns=CASES["binder-missed"] if phase>1 else CASES["binder"]
                    for text in turns[:phase]:v.turn(text)
                    if mutation=="visitor":v.visitor="Other"
                    elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                    elif mutation=="length":v.history.insert(0,("extra","turn"))
                    else:v=TradeMotiveVisit(Individual(),"Ada")
                    self.assertNotIn(v.turn(turns[phase])[1]["route"],("question_return","missed_answer_correction"))
