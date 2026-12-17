"""Development replay of admitted visitor disclosures, not a fresh interview."""
import json
import unittest
from pach import Individual
from pach_unified import NarrativeVisit, RecollectionVisit

class BorrowedReportConversation(unittest.TestCase):
    def turn(self, visit, raw):
        reply, trace = visit.turn(raw)
        self.assertEqual(0, trace["calls"])
        self.assertEqual((raw, reply), visit.history[-1])
        print("LOAN_VISIT " + json.dumps({"participant": visit.visitor,
              "visitor": raw, "reply": reply, "trace": trace}), flush=True)
        return reply, trace

    def test_admitted_loan_and_three_purpose_classes(self):
        for raw, purpose, kind in (
            ("I borrowed a microscope.", "To compare two specimens.", "loan_examination"),
            ("I have borrowed a book.", "To read about ancient medicine.", "loan_reading"),
            ("I borrowed a screwdriver.", "To mend a clock.", "loan_repair"),
        ):
            with self.subTest(raw=raw):
                visit = RecollectionVisit(Individual(), "visitor")
                reply, trace = self.turn(visit, raw)
                self.assertEqual("visitor_narrative", trace["route"])
                self.assertEqual(1, trace["narrative_stage"])
                self.assertIn(trace["recorded"], trace["retrieved"])
                self.assertIn("?", reply)
                reply, trace = self.turn(visit, purpose)
                self.assertEqual("visitor_narrative", trace["route"])
                self.assertEqual(2, trace["narrative_stage"])
                self.assertEqual(kind, trace["narrative_reaction"])
                self.assertIsNone(trace["recorded"])

    def test_no_unauthorized_loan_or_unbound_purpose(self):
        brain = Individual()
        henry = RecollectionVisit(brain, "Henry")
        elizabeth = RecollectionVisit(brain, "Elizabeth")
        self.turn(henry, "I borrowed a microscope.")
        for raw in ("To compare two specimens.", '"I borrowed a lens."',
                    "I never borrowed a lens.", "Henry borrowed a lens.",
                    "I borrowed a lens and a book."):
            _, trace = self.turn(elizabeth, raw)
            self.assertNotIn("narrative:visitor_borrow", trace.get("retrieved", []))
            self.assertIsNone(trace["recorded"])
        _, trace = self.turn(henry, "To compare two specimens.")
        self.assertEqual("loan_examination", trace["narrative_reaction"])

    def test_interruption_and_negative_purpose(self):
        for raw in ("To read nothing and not examine it.", "To examine a specimen but not today."):
            visit = RecollectionVisit(Individual(), "visitor")
            self.turn(visit, "I borrowed a microscope.")
            _, trace = self.turn(visit, raw)
            self.assertNotIn("narrative:visitor_borrow", trace.get("retrieved", []))
        visit = RecollectionVisit(Individual(), "visitor")
        self.turn(visit, "I borrowed a microscope.")
        self.turn(visit, "Good evening.")
        _, trace = self.turn(visit, "To compare two specimens.")
        self.assertNotIn("narrative:visitor_borrow", trace.get("retrieved", []))

    def test_old_narrative_control(self):
        visit = NarrativeVisit(Individual(), "visitor")
        _, trace = self.turn(visit, "I borrowed a microscope.")
        self.assertNotIn("narrative:visitor_borrow", trace.get("retrieved", []))
        self.assertIsNotNone(trace["recorded"])
