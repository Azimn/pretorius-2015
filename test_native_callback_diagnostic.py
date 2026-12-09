"""Full offline candidate callback diagnostic; authored development cases."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class NativeCallbackDiagnostic(unittest.TestCase):
    def test_theatre_callback_ownership(self):
        prefix = ("I enjoy the theatre.", "What do you mean?",
                  "What is the time?", "I have a blue coat.")
        cases = (
            ("Is popularity evidence?", True),
            ("Does popularity prove anything?", True),
            ('He asked, "Is popularity evidence?"', False),
            ("I am not asking whether popularity is evidence.", False),
            ("My brother wonders whether popularity is evidence.", False),
            ("Is popularity evidence? I would rather not discuss it.", False),
        )
        for bridge, owned in cases:
            with self.subTest(bridge=bridge):
                visit = RecollectionVisit(Individual(), "callback-control")
                rows = []
                for utterance in (*prefix, bridge, "What would convince you?"):
                    reply, trace = visit.turn(utterance)
                    self.assertEqual(trace.get("calls"), 0)
                    self.assertEqual(visit.history[-1], (utterance, reply))
                    rows.append((reply, trace))
                if not owned:
                    self.assertNotEqual(rows[-2][1].get("initiative_kind"), "callback")
                    self.assertNotEqual(rows[-1][1].get("initiative_kind"), "followup")
                # Native substantive routes retain priority. Record actual
                # uptake rather than forcing the isolated selector's route.
                print("CALLBACK_NATIVE", repr((bridge, owned, rows[-2:])))
                if rows[-2][1].get("initiative_kind") == "callback":
                    self.assertIn("Applause", rows[-2][0])
                    if rows[-1][1].get("initiative_kind") == "followup":
                        self.assertIn("repeated", rows[-1][0])


if __name__ == "__main__":
    unittest.main()
