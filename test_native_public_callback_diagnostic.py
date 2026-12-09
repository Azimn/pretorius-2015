"""Native runtime diagnostic; authored development cases, not human evaluation."""
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit

PREFIX = ("I enjoy the theatre.", "What do you mean?",
          "What is the time?", "I have a blue coat.",
          "Is popularity evidence?")

class NativePublicCallbackDiagnostic(unittest.TestCase):
    def test_native_callback_and_controls(self):
        cases = (
            ("positive", "What would convince you?"),
            ("paraphrase", "What would count as evidence?"),
            ("quoted", 'He asked, "What would convince you?"'),
            ("negated", "I am not asking what would convince you."),
            ("third_person", "My brother wonders what would convince you."),
            ("unrelated", "What is the time?"),
            ("release", "I'd rather not discuss it."),
        )
        for label, probe in cases:
            with self.subTest(case=label):
                v = RecollectionVisit(Individual(), "visitor")
                records = []
                for visitor in PREFIX + (probe, "What would prove it?"):
                    reply, trace = v.turn(visitor)
                    self.assertEqual(trace.get("calls"), 0)
                    records.append(dict(visitor=visitor, reply=reply,
                        route=trace.get("route"), calls=trace.get("calls"),
                        initiative=trace.get("initiative_kind")))
                print("NATIVE_CALLBACK_DIAGNOSTIC", json.dumps(
                    dict(case=label, turns=records)))
                if label not in {"positive", "paraphrase"}:
                    self.assertNotEqual(records[-2]["initiative"], "followup")
                    self.assertNotEqual(records[-1]["initiative"], "followup")
                elif records[-3]["initiative"] == "callback":
                    self.assertEqual(records[-2]["initiative"], "followup")
                    self.assertIn("repeated", records[-2]["reply"])

if __name__ == "__main__":
    unittest.main()
