"""Full runtime narration uptake diagnostic, not a human quality rating."""
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit

class CompetitionOff(RecollectionVisit):
    public_competition = False

class CompetitionOn(RecollectionVisit):
    public_competition = True

class NativeNarrationUptake(unittest.TestCase):
    def test_paired_native_sessions(self):
        cases = (
            ("action", ("I tested the chronometer.", "It still failed.")),
            ("variant", ("I examined the pendulum.", "It still failed.")),
            ("variant2", ("I adjusted the valve.", "It still failed.")),
            ("negated", ("I did not test the chronometer.", "It still failed.")),
            ("third_person", ("He tested the chronometer.", "It still failed.")),
            ("quoted", ('He said "I tested the chronometer."', "It still failed.")),
            ("hypothetical", ("Suppose I tested the chronometer.", "It still failed.")),
            ("unrelated", ("The weather is pleasant.", "It still failed.")),
        )
        for label, prompts in cases:
            for cls in (CompetitionOff, CompetitionOn):
                with self.subTest(case=label, mode=cls.__name__):
                    visit = cls(Individual(), "Mr. Bell")
                    for index, prompt in enumerate(prompts):
                        speech, trace = visit.turn(prompt)
                        self.assertEqual(trace.get("calls"), 0)
                        self.assertEqual(visit.history[-1], (prompt, speech))
                        keys = trace.get("retrieved", [])
                        print("NATIVE_NARRATION", json.dumps(dict(
                            case=label, mode=cls.__name__, turn=index+1,
                            visitor=prompt, pretorius=speech, trace=trace),
                            default=str, ensure_ascii=False))
                        if label not in ("action", "variant", "variant2"):
                            self.assertFalse(any("narration:action" in k for k in keys))
                        # Positive reachability is measured rather than assumed:
                        # earlier successful routes may legitimately own the turn.
                        if any("narration:action_outcome" in k for k in keys):
                            self.assertEqual(index, 1)
                            self.assertIsNotNone(visit.grounding_focus)
                            self.assertEqual(visit.grounding_focus.stage, "outcome")

if __name__ == "__main__":
    unittest.main()
