import json
from pathlib import Path
import unittest
from pach import Individual
from pach_reciprocal_objection import ReciprocalObjectionVisit
from pach_objection_acknowledgment import ObjectionAcknowledgmentVisit

CASES = json.loads(Path("evaluation/evidence/2026-12-25-objection-acknowledgment/cases.json").read_text())
TARGETS = {
    "cloud-question-0": "stated_subject_choice", "cloud-question-1": "understanding",
    "cloud-question-2": "assent", "cloud-question-3": "dissent", "cloud-question-4": "stated_subject_choice",
    "proof-errors-0": "understanding", "proof-errors-1": "assent", "proof-errors-2": "dissent",
    "proof-errors-3": "understanding", "ink-reason-0": "assent", "ink-reason-1": "understanding",
    "ink-reason-2": "dissent", "ink-reason-3": "dissent",
    "press-worn-0": "understanding", "press-worn-1": "assent", "press-worn-2": "assent",
    "proof-report-0": "understanding", "proof-report-1": "assent",
    "light-changes-0": "understanding", "light-changes-1": "dissent", "repeat": "understanding",
}

class ObjectionAcknowledgmentTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            a,b = ReciprocalObjectionVisit(Individual(),name),ObjectionAcknowledgmentVisit(Individual(),name)
            for i,text in enumerate(turns,1):
                ar,at=a.turn(text);br,bt=b.turn(text)
                self.assertEqual(b.history[-1],(text,br))
                self.assertEqual(bt["calls"],0)
                if name in TARGETS and i==5:
                    self.assertEqual(at["route"],"repair")
                    self.assertEqual(bt["route"],"objection_acknowledgment")
                    self.assertEqual(bt["stance"],TARGETS[name])
                    self.assertEqual((bt["previous_objection"],bt["basis_reply"]),b.history[-2])
                    self.assertFalse(bt["verified_fact"])
                    self.assertFalse(bt["commitment_created"])
                elif name=="repeat" and i==6:
                    self.assertEqual(bt["route"],"repair")
                else:
                    self.assertEqual(ar,br)
                    for t in (at,bt): t.pop("elapsed_ms",None)
                    self.assertEqual(at,bt)

    def test_binding(self):
        for name in ("cloud-question-0","proof-errors-0"):
            turns=CASES[name]
            for mutation in ("visitor","pair","length","fresh"):
                v=ObjectionAcknowledgmentVisit(Individual(),"Ada")
                for text in turns[:4]:v.turn(text)
                if mutation=="visitor": v.visitor="Clara"
                elif mutation=="pair": v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length": v.history.insert(0,("extra","turn"))
                else:v=ObjectionAcknowledgmentVisit(Individual(),"Clara")
                self.assertNotEqual(v.turn(turns[4])[1]["route"],"objection_acknowledgment")
