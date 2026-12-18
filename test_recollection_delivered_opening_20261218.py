"""Regression: selected but suppressed recollection must not license detail."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit

class DeliveredOpening(unittest.TestCase):
    def test_suppressed_opening(self):
        v = RecollectionVisit(Individual(), "Henry")
        v.turn("I borrowed a microscope.")
        reply, trace = v.turn("To compare two specimens.")
        self.assertEqual("wrong_chart", trace.get("recollection"))
        self.assertIsNotNone(v.recollection_pending)
        raw, _ = v.history[-1]
        v.history[-1] = (raw, "Now that interests me.")
        reply, trace = v.turn("What was wrong with the curve?")
        self.assertNotEqual("conversation_recollection", trace["route"])
        self.assertIsNone(v.recollection_pending)
