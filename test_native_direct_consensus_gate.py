"""Native development gate for the observed consensus repair loop.
Not an independent or held-out conversation evaluation.
"""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class NativeDirectConsensusGate(unittest.TestCase):
    def exchange(self, prefix, question, followup):
        visit = RecollectionVisit(Individual(), "native-consensus-gate")
        rows = []
        for utterance in (*prefix, question, followup):
            reply, trace = visit.turn(utterance)
            self.assertEqual(trace.get("calls"), 0)
            self.assertEqual(visit.history[-1], (utterance, reply))
            rows.append((reply, trace))
        print("NATIVE_CONSENSUS_GATE", repr((prefix, question, followup, rows)))
        return rows[-2:]

    def test_direct_and_contextual_followup(self):
        for prefix in ((), ("I enjoy the theatre.", "What do you mean?",
                            "What is the time?", "I have a blue coat.")):
            for question in ("Is popularity evidence?",
                             "Does widespread agreement make a theory true?"):
                with self.subTest(prefix=prefix, question=question):
                    (reply, trace), (follow, next_trace) = self.exchange(prefix, question, "What would persuade you?")
                    self.assertNotEqual(trace.get("route"), "repair")
                    self.assertTrue("conviction for evidence" in reply or
                                    "propositions were true" in reply, reply)
                    if not prefix:
                        self.assertNotIn("Remember", reply)
                    self.assertNotEqual(next_trace.get("route"), "repair")
                    self.assertIn("repeated", follow)

    def test_mind_change_context(self):
        for prefix in ((), ("I enjoy the theatre.", "What do you mean?",
                            "What is the time?", "I have a blue coat.")):
            with self.subTest(prefix=prefix):
                (reply, trace), (follow, next_trace) = self.exchange(
                    prefix, "Is popularity evidence?", "What would change your mind?")
                self.assertTrue("conviction for evidence" in reply or
                                "propositions were true" in reply, reply)
                self.assertIn("appreciative audience", follow)
                self.assertNotEqual(next_trace.get("route"), "repair")
        for question, followup in (
            ("What is the time?", "What would change your mind?"),
            ("Is popularity evidence?", "What would change your mind about leaving?"),
            ("Is popularity evidence?", 'He asked, "What would change your mind?"'),
            ("Is popularity evidence?", "I am not asking what would change your mind."),
        ):
            with self.subTest(question=question, followup=followup):
                _, (follow, trace) = self.exchange((), question, followup)
                self.assertNotIn("appreciative audience", follow)

    def test_negative_ownership(self):
        for question in ('He asked, "Is popularity evidence?"',
                         "I am not asking whether popularity is evidence.",
                         "My brother wonders whether popularity is evidence.",
                         "Is popularity evidence? I would rather not discuss it.",
                         "What is the time?"):
            with self.subTest(question=question):
                (reply, trace), (follow, next_trace) = self.exchange((), question, "What would persuade you?")
                self.assertNotIn("conviction for evidence", reply)
                self.assertNotIn("propositions were true", reply)
                self.assertNotIn("appreciative audience", follow)
                self.assertNotEqual(next_trace.get("initiative_kind"), "followup")


if __name__ == "__main__":
    unittest.main()
