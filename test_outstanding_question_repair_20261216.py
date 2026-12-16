"""Developmental regression for outstanding question continuity, not fresh evaluation."""
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit

class OutstandingQuestionRepair(unittest.TestCase):
    def test_question_then_unresolved_statement(self):
        observed_repairs = 0
        for participant in ("Henry Frankenstein", "visitor"):
            for statement in ("You have not addressed my concern.", "That is beside the point."):
                with self.subTest(participant=participant, statement=statement):
                    v = RecollectionVisit(Individual(), participant)
                    first = "Why have you come?"
                    reply, trace = v.turn(first)
                    first_route = trace["route"]
                    print("OUTSTANDING_QUESTION " + json.dumps(dict(participant=participant, visitor=first, reply=reply, trace=trace)), flush=True)
                    self.assertEqual(trace["calls"], 0)
                    reply, trace = v.turn(statement)
                    print("OUTSTANDING_QUESTION " + json.dumps(dict(participant=participant, visitor=statement, reply=reply, trace=trace)), flush=True)
                    self.assertEqual(trace["calls"], 0)
                    self.assertEqual(v.history[-1], (statement, reply))
                    if first_route == "repair" and trace["route"] == "repair":
                        observed_repairs += 1
                        self.assertNotEqual(trace.get("repair_strategy"), "subject_invitation")
        self.assertGreater(observed_repairs, 0, "Repair path not exercised; revisit this probe if comprehension improves")

    def test_unrelated_statement_control(self):
        v = RecollectionVisit(Individual(), "visitor")
        for raw in ("The brass hinge is crooked.", "There is a chip in the saucer."):
            reply, trace = v.turn(raw)
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(v.history[-1], (raw, reply))
            self.assertNotEqual(trace.get("repair_strategy"), "question_acknowledgment")

if __name__ == "__main__":
    unittest.main()
