import unittest

from pach import Individual
from pach_habits import HabitVisit
from pach_observation import ObservationVisit

class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.v=ObservationVisit(Individual(),"visitor")
    def turn(self,text):
        n=len(self.v.history)
        reply,t=self.v.turn(text)
        self.assertEqual(len(self.v.history),n+1)
        self.assertEqual(self.v.history[-1],(text,reply))
        self.assertEqual(t["calls"],0)
        self.assertEqual(self.v.individual.visitor_reports,{})
        return reply,t
    def test_control_when_unrelated(self):
        old=HabitVisit(Individual(),"visitor")
        for q in ("Good evening.","Could I open this window?","No, leave it shut.","I thank you."):
            self.assertEqual(self.turn(q)[0],old.turn(q)[0])
    def test_conditional_contrast_is_not_a_causal_claim(self):
        r,t=self.turn("I noticed the strip curl while it was damp but it lay flat after I dried it.")
        self.assertIn("after you dried it",r)
        self.assertEqual(t["retrieved"],["evidence:contrast"])
        self.assertEqual({x["subject"] for x in t["evidence"]},{"strip"})
        self.assertIsNone(t["repeated_result"])
    def test_repeat_keeps_result_open_and_answers_chance(self):
        self.turn("Why do you mistrust a single observation?")
        r,t=self.turn("I did. Four times, and with another plate. Do you think it was chance?")
        self.assertIn("wouldn't say yet",r)
        self.assertIsNone(t["repeated_result"])
        self.assertEqual(t["trial_count"],"Four times")
        self.assertEqual(t["variation"],"another plate")
    def test_repeat_explicit_same_without_named_outcome(self):
        self.turn("The disc darkened.")
        r,t=self.turn("I repeated the test twice with a fresh disc, with the same result.")
        self.assertIn("doesn't tell us why",r)
        self.assertTrue(t["repeated_result"])
        self.assertEqual(t["pending_evidence"],None)
    def test_result_not_assigned_to_wrong_event(self):
        self.turn("The disc darkened.")
        self.turn("I repeated the test twice.")
        self.assertNotIn("evidence:reported_repeat",self.turn("It clicked every time.")[1]["retrieved"])
    def test_correction_preserves_second_object_and_readback(self):
        self.turn("The mica strip curled. The copper strip moved.")
        r,t=self.turn("No, the mica strip never curled.")
        self.assertIn("mica strip",r)
        self.assertEqual({x["subject"]:x["positive"] for x in t["evidence"]},
                         {"copper strip":True,"mica strip":False})
        self.assertIn("copper strip moved",self.turn("And the copper strip?")[0])
    def test_uncertain_pronoun_never_overwrites(self):
        self.turn("The left needle moved. The right needle moved.")
        r,t=self.turn("It didn't move.")
        self.assertIn("Which observation",r)
        self.assertTrue(all(x["positive"] for x in t["evidence"]))
    def test_second_person_hearsay_and_quote_cannot_become_a_report(self):
        for q in ("If the clock moved, I would notice.","He said the clock moved.",
                  "I saw 'the clock moved' in his book.", "Did the clock move?",
                  "The clock moved, or so I am told."):
            with self.subTest(q=q):
                self.assertNotEqual(self.turn(q)[1]["route"],"observation")
    def test_privacy_erases_pointer_even_with_report(self):
        self.turn("The bell rang.")
        self.turn("The clock stopped. I would rather not discuss it.")
        self.assertIsNone(self.v.observations)
        self.assertNotEqual(self.turn("It did not stop.")[1]["route"],"observation")
    def test_one_acknowledgment_can_bridge_not_two(self):
        self.turn("The clock stopped.")
        self.turn("Quite.")
        self.assertEqual(self.turn("I tried it twice.")[1]["route"],"observation")
        self.turn("Very well.")
        self.turn("Quite.")
        self.assertIsNone(self.v.observations)
    def test_named_opposite_change_is_explicit_revision(self):
        self.turn("The silver clasp slipped under a load. The steel clasp held.")
        _,t=self.turn("No, the silver clasp held.")
        e={r["subject"]:r["event"] for r in t["evidence"]}
        self.assertEqual(e,{"silver clasp":"hold","steel clasp":"hold"})
    def test_requested_hospitality_and_followup_both_addressed(self):
        self.turn("The float rose.")
        self.turn("I repeated the test twice, with the same result.")
        r,t=self.turn("May I set my case on the table? What would you try next?")
        self.assertIn("By all means",r)
        self.assertIn("float",r)
        self.assertEqual(t["unhandled"],[])
    def test_new_subject_does_not_claim_same_outcome(self):
        self.turn("The clock stopped.")
        self.turn("I repeated the test twice, with the same result.")
        _,t=self.turn("The glass darkened beneath the lamp.")
        self.assertIsNone(t["repeated_result"])

    def test_explicit_referent_and_coordinated_result(self):
        r,t=self.turn("The dial is what puzzles me; it turned on the bench and stopped when the cover was fitted.")
        # A new noun outside the supported set should not be invented by a pronoun.
        self.assertNotEqual(t["route"],"observation")
        r,t=self.turn("The wheel is what puzzles me; it turned on the bench and stopped when the cover was fitted.")
        self.assertIn("wheel turned on the bench",r)
        self.assertIn("stopped when the cover was fitted",r)
        self.assertEqual(t["unhandled"],[])

    def test_named_repeat_stays_with_early_report(self):
        self.turn("The red needle moved. The white float rose.")
        r,t=self.turn("I tested the red needle again, with the same result.")
        self.assertTrue(t["repeated_result"])
        self.assertEqual(t["repeat_subject"],"red needle")
        self.assertIn("red needle",self.turn("What would you try next?")[0])

    def test_repeat_without_named_target_is_ambiguous_for_two_reports(self):
        self.turn("The red needle moved. The white float rose.")
        r,t=self.turn("I repeated the test twice, with the same result.")
        self.assertIn("Which observation",r)
        self.assertIsNone(t["repeated_result"])

    def test_fronted_condition_remembers_other_outcome(self):
        r,t=self.turn("The bell rang beneath the cover. On the bench it worked properly.")
        self.assertEqual(t["retrieved"],["evidence:contrast"])
        self.assertEqual(set(t["covered"]),{0,1})
        self.assertIn("on the bench",r)
