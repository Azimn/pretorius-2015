import unittest
from pach import Individual
from pach_integrated import IntegratedVisit, OFFLINE, INTEGRATED

class IntegratedTest(unittest.TestCase):
    def setUp(self):
        self.v = IntegratedVisit(Individual(), "visitor", OFFLINE)

    def test_taste_certainty(self):
        self.v.turn("Do you like music?")
        reply, t = self.v.turn("Are you really sure?")
        self.assertIn("tastes", reply)
        self.assertEqual(t["calls"], 0)
        self.assertIn("taste", t["retrieved"][0])

    def test_evidence_certainty(self):
        self.v.turn("Do you trust an unexplained result?")
        reply, t = self.v.turn("Are you sure?")
        self.assertIn("evidence", reply)
        self.assertEqual(t["calls"], 0)

    def test_unknown_certainty_after_social_turn(self):
        self.v.turn("Good evening, Doctor.")
        reply, t = self.v.turn("Are you sure?")
        self.assertEqual(reply, "About which point?")
        self.assertNotIn("evidence", reply)

    def test_scientist_and_legacy_both_reachable(self):
        self.assertIn("scientist", self.v.turn("Are you a villain?")[0])
        self.assertEqual(self.v.turn("Might I ask you something?")[0], "By all means.")

    def test_loss_and_privacy(self):
        reply, t = self.v.turn("My brother died last week. I have not much appetite for company.")
        self.assertEqual(t["route"], "authored_social")
        self.assertNotIn("?", reply)

    def test_subject_release_no_gambit(self):
        self.v.turn("What would you like to discuss?")
        _, t = self.v.turn("Could we change the subject?")
        self.assertEqual(t["route"], "authored_social")
        self.assertIsNone(self.v._active_disposition)

    def test_explicit_invitation_is_gambit(self):
        _, t = self.v.turn("What would you like to discuss?")
        self.assertEqual(t["route"], "authored_gambit")
        self.assertEqual(t["calls"], 0)

    def test_repeated_disagreement_varies(self):
        self.v.turn("Are you a good man?")
        a, _ = self.v.turn("Surely kindness is more than a matter of convenience.")
        b, _ = self.v.turn("I disagree.")
        self.assertNotEqual(a, b)

    def test_visitor_preference_and_negation(self):
        a, t = self.v.turn("I like music.")
        self.assertEqual(t["route"], "authored_preference")
        b, t = self.v.turn("I don't like music.")
        self.assertNotEqual(a, b)
        self.assertFalse(self.v.individual.visitor_reports)

    def test_reported_and_compound_preference_not_captured(self):
        for q in ('He said "I like music."', "I like music. My brother is ill.",
                  "My sister likes music."):
            _, t = self.v.turn(q)
            self.assertNotEqual(t["route"], "authored_preference")

    def test_repeat_and_recall(self):
        self.v.turn("I borrowed a brass rule.")
        self.v.turn("Can we begin again?")
        a, t = self.v.turn("What did I borrow?")
        self.assertIn("brass rule", a)
        b, t = self.v.turn("Could you repeat that?")
        self.assertEqual(a, b)
        self.assertEqual(t["calls"], 0)

    def test_offline_unmatched_is_real_fallback(self):
        _, t = self.v.turn("The shoemaker's awning is askew.")
        self.assertEqual(t["calls"], 0)
        self.assertEqual(t["route"], "repair")

    def test_model_available_for_residual(self):
        calls = []
        def gen(messages):
            calls.append(messages)
            return "A curious thing.", {}
        v = IntegratedVisit(Individual(), "visitor", INTEGRATED, gen)
        _, t = v.turn("The shoemaker's awning is askew.")
        self.assertEqual(t["calls"], 1)
        self.assertEqual(len(calls), 1)
        self.assertIn("Discovery is the objective", calls[0][0]["content"])

if __name__ == "__main__":
    unittest.main()
