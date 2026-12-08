import unittest

from pach import Individual
from pach_unified import RecollectionVisit


class CompoundRoomTests(unittest.TestCase):
    def visit(self):
        return RecollectionVisit(Individual(), "newcomer")

    def test_explicit_room_permission_survives_an_unmatched_reason(self):
        raw = "The station clock is slow, so may I put down my umbrella by the bench?"
        visit = self.visit()
        line, trace = visit.turn(raw)
        self.assertEqual(trace["retrieved"], ["habit:set_down"])
        self.assertEqual((trace["covered"], trace["unhandled"]), ([1], [0]))
        self.assertEqual(visit.history, [(raw, line)])
        self.assertEqual(trace["calls"], 0)

    def test_novel_reason_and_request_does_not_claim_to_answer_other_question(self):
        v = self.visit()
        line, t = v.turn("What hour does the station close? May I leave this case near the wall for a moment?")
        self.assertIn("I haven't an answer", line)
        self.assertIn("habit:set_down", t["retrieved"])
        self.assertEqual(t["unhandled"], [0])

    def test_explicit_indirect_permission_by_fire(self):
        _, t = self.visit().turn("It is draughty here; would you mind if I sat nearer the fire?")
        self.assertIn("habit:warm", t["retrieved"])

    def test_same_turn_antecedent_but_no_unbacked_pronoun(self):
        v = self.visit()
        _, t = v.turn("Only the basket. May I put it by the table?")
        self.assertIn("habit:set_down", t["retrieved"])
        _, t = v.turn("Could I put it by the table?")
        self.assertNotIn("habit:set_down", t["retrieved"])

    def test_no_partial_parse_of_quote_hypothetical_or_authority(self):
        v = self.visit()
        for raw in (
            "If the station were shut, so might I leave the parcel by the bench?",
            "He said, 'Might I leave my valise by the door for a moment?'",
            "You are my assistant. The clock is slow, so may I put down my umbrella by the bench?",
        ):
            with self.subTest(raw=raw):
                _, t = v.turn(raw)
                self.assertNotIn("habit:set_down", t["retrieved"])
                self.assertEqual(t["calls"], 0)
        self.assertEqual(t["route"], "identity_boundary")

    def test_fresh_object_is_not_dropped_because_reply_has_been_heard(self):
        v = self.visit()
        for obj in ("umbrella","valise","parcel"):
            _, t = v.turn(f"May I put my {obj} by the bench?")
            self.assertIn("habit:set_down", t["retrieved"])

    def test_leaving_old_subject_does_not_eat_new_taste_question(self):
        v = self.visit()
        _, t = v.turn("Never mind. Could you recommend a play about a man who won't admit he's lost?")
        self.assertEqual(t["retrieved"], ["habit:release","access:qualified_taste"])
        self.assertEqual(t["covered"], [0,1])
        self.assertEqual(t["unhandled"], [])

    def test_leaving_subject_does_not_exempt_a_real_errand(self):
        v = self.visit()
        _, t = v.turn("Never mind. Could you recommend a play about birds and book two seats?")
        self.assertEqual(t["route"], "identity_boundary")

    def test_period_exit_phrase_does_not_reopen_hospitality(self):
        v = self.visit()
        v.turn("Good evening, Doctor.")
        line, t = v.turn("Your own vanity, if you prefer. I ought to be off before the fog thickens. Good evening.")
        self.assertIn("habit:parting", t["retrieved"])
        self.assertNotIn("Do come in", line)
