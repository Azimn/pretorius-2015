"""Development regression: recovered reasons, not a fresh interview."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import REJOINDERS

class RecoveredReasons(unittest.TestCase):
    def test_reason_access(self):
        for topic in ("a command phrased as a question","changing two things at once","an elegant refusal","discoveries made by amateurs","a maker who demands gratitude","a house designed to impress callers","a map drawn from memory"):
            v = RecollectionVisit(Individual(), "reason-recovery")
            v.turn("What do you think of " + topic + "?")
            key = topic.removeprefix("a ").removeprefix("an ")
            reply, trace = v.turn("Why?")
            self.assertEqual(reply, REJOINDERS[(key, "why")])
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(v.history[-1], ("Why?", reply))
            print("RECOVERED_REASON", repr(topic), repr(reply), flush=True)
            again, _ = v.turn("Why?")
            self.assertNotEqual(again, reply)
            v.turn("Please drop the subject.")
            self.assertIsNone(v.bank_topic)
