import json
from pathlib import Path
import unittest
from pach import Individual
from pach_material_limitation import MaterialLimitationVisit
from pach_motive_reciprocal import MotiveReciprocalVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-painting-motive/cases.json").read_text())
RECIP={"flowers-own","flowers-method","flowers-variant","recommend","recommend-variant","type-own","type-variant","shadow","copy","choose","tired","wrong-follow","late-follow","repeated","follow-quoted","follow-negated"}
FOLLOW={"shadow","copy","choose","tired"}

class MotiveTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=MaterialLimitationVisit(Individual(),name),MotiveReciprocalVisit(Individual(),name)
                routes=[]
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    routes.append(bt["route"])
                    self.assertEqual(b.history[-1],(text,br))
                    if bt["route"] in ("motive_reciprocal","motive_followthrough"):
                        self.assertEqual(at["route"],"repair")
                        self.assertEqual(bt["calls"],0)
                        self.assertFalse(bt["verified_fact"]);self.assertFalse(bt["commitment_created"])
                        self.assertEqual(bt["previous_turn"],b.history[-2][0])
                        self.assertEqual(bt["basis_reply"],b.history[-2][1])
                    elif ar!=br:
                        # A consumed repair changes rotation of subsequent generic repairs.
                        self.assertIn("motive_reciprocal",routes[:-1])
                        self.assertEqual((at["route"],bt["route"]),("repair","repair"))
                        self.assertEqual((at["calls"],bt["calls"]),(0,0))
                self.assertEqual(routes.count("motive_reciprocal"),int(name in RECIP))
                self.assertEqual(routes.count("motive_followthrough"),int(name in FOLLOW))
    def test_binding_mutations(self):
        for phase in (2,3):
            for mutation in ("visitor","pair","length","fresh"):
                with self.subTest(phase=phase,mutation=mutation):
                    v=MotiveReciprocalVisit(Individual(),"Ada")
                    turns=CASES["copy"]
                    for text in turns[:phase]:v.turn(text)
                    if mutation=="visitor":v.visitor="Other"
                    elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                    elif mutation=="length":v.history.insert(0,("extra","turn"))
                    else:v=MotiveReciprocalVisit(Individual(),"Ada")
                    self.assertNotIn(v.turn(turns[phase])[1]["route"],("motive_reciprocal","motive_followthrough"))
