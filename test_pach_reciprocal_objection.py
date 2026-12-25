import json
from pathlib import Path
import unittest
from pach import Individual
from pach_reciprocal_closure import ReciprocalClosureVisit
from pach_reciprocal_objection import ReciprocalObjectionVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-reciprocal-objection/cases.json").read_text())
TARGETS={"cloud-question":"preference","cloud-statement":"preference","sky-question":"preference",
         "light-changes":"method_limitation","proof-oversight":"reason","proof-errors":"reason",
         "proof-report":"reported_result","press-worn":"reason","press-ink":"reason","ink-reason":"reason","repeat":"preference"}
class ReciprocalObjectionTests(unittest.TestCase):
    def test_frozen(self):
        for name,turns in CASES.items():
            a,b=ReciprocalClosureVisit(Individual(),name),ReciprocalObjectionVisit(Individual(),name)
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                self.assertEqual(bt["calls"],0)
                if name in TARGETS and i==4:
                    self.assertEqual(at["route"],"repair")
                    self.assertEqual(bt["route"],"reciprocal_objection")
                    self.assertEqual(bt["objection_kind"],TARGETS[name])
                    self.assertFalse(bt["verified_fact"])
                    self.assertFalse(bt["commitment_created"])
                    self.assertEqual((bt["previous_question"],bt["basis_reply"]),b.history[-2])
                    self.assertEqual(bt["visitor_report"],text if name=="proof-report" else None)
                elif (name,i)==("repeat",5):
                    self.assertEqual(bt["route"],"repair")
                else:
                    self.assertEqual(ar,br)
                    for t in (at,bt):t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)
    def test_binding(self):
        for name in ("cloud-question","proof-report"):
            for mutation in ("visitor","pair","length","fresh"):
                turns=CASES[name]
                v=ReciprocalObjectionVisit(Individual(),"Ada")
                for x in turns[:3]:v.turn(x)
                if mutation=="visitor":v.visitor="Clara"
                elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length":v.history.insert(0,("extra","turn"))
                else:v=ReciprocalObjectionVisit(Individual(),"Clara")
                self.assertNotEqual(v.turn(turns[3])[1]["route"],"reciprocal_objection")
