"""Native spoken correction and owner isolation; development regression only."""
import json
import unittest
from pach import Individual, Visit
from pach_unified import RecollectionVisit


class SpokenReportCorrection(unittest.TestCase):
    def turn(self, visit, utterance):
        reply, trace = visit.turn(utterance)
        self.assertEqual(0, trace["calls"])
        self.assertEqual((utterance, reply), visit.history[-1])
        print("REPORT_CORRECTION " + json.dumps({
            "participant": visit.visitor, "visitor": utterance,
            "reply": reply, "trace": trace,
        }), flush=True)
        return reply, trace

    def test_spoken_correction_and_owner_isolation(self):
        individual = Individual()
        henry = RecollectionVisit(individual, "Henry Frankenstein")
        elizabeth = RecollectionVisit(individual, "Elizabeth")
        self.turn(henry, "I borrowed a microscope.")
        self.turn(elizabeth, "I borrowed a book.")
        old = individual.visitor_reports[henry.visitor]
        reply, trace = self.turn(henry, "Actually, I borrowed a lens.")
        new = individual.visitor_reports[henry.visitor]
        self.assertEqual("I see. You meant a lens, then.", reply)
        self.assertEqual("procedural_memory", trace["route"])
        self.assertEqual(new.id, trace["recorded"])
        self.assertIn(new.id, trace["retrieved"])
        self.assertNotEqual(old.id, new.id)
        for utterance in (
            "Henry borrowed a telescope.",
            "I never borrowed a telescope.",
            '"I borrowed a telescope."',
            "I borrowed a lens and a telescope.",
        ):
            _, trace = self.turn(henry, utterance)
            self.assertIsNone(trace["recorded"], utterance)
            self.assertEqual(new, individual.visitor_reports[henry.visitor])
        for who, expected in (("Henry Frankenstein", "a lens"), ("Elizabeth", "a book")):
            reply, trace = self.turn(RecollectionVisit(individual, who), "What did I borrow?")
            self.assertIn(expected, reply)
            self.assertEqual("procedural_memory", trace["route"])
            self.assertEqual([individual.visitor_reports[who].id], trace["retrieved"])
        reply, trace = self.turn(RecollectionVisit(individual, "stranger"), "What did I borrow?")
        self.assertNotIn("lens", reply)
        self.assertNotIn("book", reply)
        self.assertEqual([], trace["retrieved"])

    def test_historical_control_not_activated(self):
        visit = Visit(Individual(), "Henry Frankenstein", "hybrid-offline")
        self.turn(visit, "I borrowed a microscope.")
        reply, trace = self.turn(visit, "Actually, I borrowed a lens.")
        self.assertEqual("repair", trace["route"])
        self.assertNotIn("You meant", reply)
        self.assertIsNotNone(trace["recorded"])


if __name__ == "__main__":
    unittest.main()
