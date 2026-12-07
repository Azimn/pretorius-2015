import json
import unittest
from pathlib import Path
from evaluation.pach_adaptive import Visitor

DATA = json.loads((Path(__file__).parent / "evaluation/pach_adaptive_goals.json").read_text(encoding="utf-8"))
CARDS = {x["key"]: x for x in DATA["cards"]}
PROFILE = DATA["visitors"][0]

class AdaptiveVisitorTest(unittest.TestCase):
    def visitor_at_topic(self):
        v = Visitor(PROFILE, CARDS)
        v.next()
        v.next("Do come in.")
        return v

    def test_question_and_statement_change_next_actual_input(self):
        a, b = self.visitor_at_topic(), self.visitor_at_topic()
        q1, route1, _ = a.next("What happened to the violin?")
        q2, route2, _ = b.next("Quite. I prefer a shorter concert.")
        self.assertNotEqual(q1, q2)
        self.assertEqual(route1, "answer_matched_question")
        self.assertEqual(route2, "challenge_after_statement")

    def test_repair_and_role_break_have_distinct_decisions(self):
        a, b = self.visitor_at_topic(), self.visitor_at_topic()
        self.assertEqual(a.next("I do not follow you.")[1], "rephrase_after_repair")
        self.assertEqual(b.next("I am a fictional character.")[1], "role_break_repair")

    def test_all_profiles_exactly_thirty_turns(self):
        for p in DATA["visitors"]:
            v = Visitor(p, CARDS)
            reply = None
            for i in range(30):
                q, decision, topic = v.next(reply)
                self.assertTrue(q)
                reply = "Quite."
            self.assertEqual(decision, "departure")
            with self.assertRaises(StopIteration):
                v.next(reply)

    def test_requires_real_prior_reply(self):
        v = Visitor(PROFILE, CARDS)
        v.next()
        with self.assertRaises(ValueError):
            v.next()

    def test_two_cohorts_four_visitors_each(self):
        self.assertEqual(len({p["key"] for p in DATA["visitors"]}), 8)
        for c in (1,2):
            self.assertEqual(sum(p["cohort"] == c for p in DATA["visitors"]), 4)

if __name__ == "__main__":
    unittest.main()
