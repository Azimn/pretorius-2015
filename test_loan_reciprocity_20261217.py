"""Development replays for grounded reports and voluntary public recollection."""
import json
import unittest
from pach import Individual
from pach_private_life import BANK
from pach_recollection import related
from pach_unified import RecollectionVisit
from pach_visitor_narrative import grounded_loan_question


class LoanReciprocity(unittest.TestCase):
    def turn(self, visit, raw):
        reply, trace = visit.turn(raw)
        self.assertEqual(0, trace["calls"])
        self.assertEqual((raw, reply), visit.history[-1])
        print("LOAN_RECIPROCITY " + json.dumps({
            "participant": visit.visitor, "visitor": raw, "reply": reply,
            "route": trace["route"], "recorded": trace.get("recorded"),
            "reaction": trace.get("narrative_reaction"),
            "recollection": trace.get("recollection"),
            "retrieved": trace.get("retrieved")}), flush=True)
        return reply, trace

    def test_grounded_opening_and_alternate(self):
        for raw, expected in (
            ("I borrowed a microscope.", "What did you need the microscope for?"),
            ("I have borrowed a book.", "What did you need the book for?"),
            ("I borrowed a screwdriver.", "What did you need the screwdriver for?"),
        ):
            visit = RecollectionVisit(Individual(), "visitor")
            reply, trace = self.turn(visit, raw)
            self.assertEqual(expected, reply)
            self.assertIn(trace["recorded"], trace["retrieved"])
        self.assertEqual("What did you need the atlas for?",
                         grounded_loan_question("an atlas", set()))
        first = grounded_loan_question("a microscope", set())
        alternate = grounded_loan_question("a microscope", {first})
        self.assertNotEqual(first, alternate)
        self.assertIsNone(grounded_loan_question("a thing that was wrong", set()))

    def test_four_turn_reciprocal_conversation_and_custody(self):
        visit = RecollectionVisit(Individual(), "Henry")
        _, first = self.turn(visit, "I borrowed a microscope.")
        reply, second = self.turn(visit, "To compare two specimens.")
        self.assertEqual("loan_examination", second["narrative_reaction"])
        self.assertEqual("wrong_chart", second.get("recollection"))
        self.assertIn("Now that interests me", reply)
        card = BANK["wrong_chart"]
        self.assertIn(card.opening[0], reply)
        self.assertIn("private:wrong_chart:opening", second["retrieved"])
        self.assertIsNone(second["recorded"])
        reply, third = self.turn(visit, "What was wrong with the curve?")
        self.assertNotEqual("repair", third["route"])
        self.assertIn(card.detail[0], reply)
        self.assertIsNone(third["recorded"])
        reply, fourth = self.turn(visit, "What did I borrow?")
        self.assertIn("a microscope", reply)
        self.assertIn(first["recorded"], fourth["retrieved"])
        self.assertEqual(first["recorded"], visit.individual.visitor_reports["Henry"].id)
        self.assertEqual(0, visit.trust)

    def test_wrong_purpose_unrelated_item_and_blocked_card(self):
        self.assertIsNone(related("visitor_borrow", "I borrowed a microscope."))
        self.assertIsNone(related("visitor_borrow", "I borrowed a microscope.", "loan_repair"))
        for opening, purpose in (
            ("I borrowed a microscope.", "To fix a clasp."),
            ("I borrowed a screwdriver.", "To examine a loose screw."),
        ):
            visit = RecollectionVisit(Individual(), "visitor")
            self.turn(visit, opening)
            _, trace = self.turn(visit, purpose)
            self.assertNotIn("recollection", trace)
        visit = RecollectionVisit(Individual(), "visitor")
        visit._blocked.add("wrong_chart")
        self.turn(visit, "I borrowed a microscope.")
        _, trace = self.turn(visit, "To compare two specimens.")
        self.assertNotIn("recollection", trace)

    def test_interruption_and_second_participant(self):
        brain = Individual()
        first = RecollectionVisit(brain, "Henry")
        second = RecollectionVisit(brain, "Elizabeth")
        self.turn(first, "I borrowed a microscope.")
        self.turn(first, "Good evening.")
        _, trace = self.turn(first, "To compare two specimens.")
        self.assertNotIn("recollection", trace)
        _, trace = self.turn(second, "To compare two specimens.")
        self.assertNotIn("recollection", trace)
        self.assertNotIn("Elizabeth", brain.visitor_reports)
        self.turn(first, "I borrowed a thermometer.")
        _, trace = self.turn(first, "To measure the temperature.")
        self.assertEqual("wrong_chart", trace.get("recollection"))
        self.turn(first, "Never mind.")
        self.assertIsNone(first.recollection_pending)
        _, trace = self.turn(first, "What was wrong with the curve?")
        self.assertNotEqual("conversation_recollection", trace["route"])


if __name__ == "__main__":
    unittest.main()
