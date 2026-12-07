import unittest
from pach import Individual
from pach_habits import HabitVisit, clauses
from pach_ordinary import OrdinaryVisit

class HabitsTest(unittest.TestCase):
    def setUp(self):
        self.visit = HabitVisit(Individual(), "visitor")

    def turn(self, text):
        reply, trace = self.visit.turn(text)
        self.assertEqual(trace["calls"],0)
        self.assertEqual(self.visit.history[-1],(text,reply))
        return reply, trace

    def test_two_questions(self):
        reply, trace = self.turn("May I sit here? Could I open this window a little?")
        self.assertIn("Sit down", reply)
        self.assertIn("Open it", reply)
        self.assertEqual(trace["covered"],[0,1])

    def test_unsupported_question_is_not_credited(self):
        reply, trace = self.turn("Could I take a seat? Where were you in 1870?")
        self.assertIn("seat", " ".join(trace["retrieved"]))
        self.assertIn("haven't an answer",reply)
        self.assertEqual(trace["unhandled"], [1])
        self.assertIsNone(self.visit.habit)

    def test_closing_stops_rejoinder(self):
        self.turn("Might I take the chair?")
        self.turn("I would rather not discuss it.")
        self.assertIsNone(self.visit.habit)
        self.assertNotIn("habit:seat_accept",self.turn("Yes, thank you.")[1]["retrieved"])

    def test_interrupting_question_beats_held_context(self):
        self.turn("May I open the window?")
        self.turn("Might I take this seat?")
        self.assertNotIn("habit:window_cancel",self.turn("No, leave it shut.")[1]["retrieved"])

    def test_quoted_question_does_not_become_the_visitor_question(self):
        text="She said, 'May I sit? I am weary.' Could I lay my case down?"
        self.assertEqual(len(clauses(text)),2)
        self.assertEqual(len(clauses("She said, ‘May I sit?’ Could I lay my case down?")),2)
        reply, trace=self.turn("My sister said, 'May I sit? I am weary.' May I put my case down?")
        self.assertEqual(trace["retrieved"],["habit:set_down"])
        self.assertNotIn("Sit down",reply)
        self.assertIsNone(self.visit.habit)

    def test_negation_and_hypothetical_preserved(self):
        for q in ("I am not weary.","If I was weary I'd ask to sit.","My sister is tired.",
                  "I might have been tired, but I am not.","I am not tired; my sister is."):
            with self.subTest(q=q):
                self.assertNotIn("habit:weary",self.turn(q)[1]["retrieved"])

    def test_material_repair_requires_explicit_claim_and_retraction(self):
        self.assertIn("Silver",self.turn("I thought it was brass. No, it was silver.")[0])
        self.assertNotIn("habit:material_change",self.turn("If it were brass. No, it was silver.")[1]["retrieved"])

    def test_letter_followup_scoped(self):
        self.assertNotIn("habit:letter_visit",self.turn("She intends to visit on Sunday.")[1]["retrieved"])
        self.assertIn("habit:letter",self.turn("I have had a letter from my cousin.")[1]["retrieved"])
        self.assertIn("habit:letter_visit",self.turn("She intends to visit on Sunday.")[1]["retrieved"])
        self.assertNotIn("habit:letter_visit",self.turn("She intends to visit on Monday.")[1]["retrieved"])

    def test_two_reports_no_fabricated_memory(self):
        self.turn("I have had a letter from my cousin. I took up drawing.")
        self.assertFalse(self.visit.individual.visitor_reports)
        self.assertTrue(self.visit.history[-1][1])

    def test_family_privacy_precedes_followup(self):
        reply, trace=self.turn("My uncle has been ill lately. I would rather not say what happened.")
        self.assertIn("sorry",reply)
        self.assertNotIn("?",reply)
        self.assertEqual(trace["covered"],[0,1])
        self.assertIsNone(self.visit.habit)

    def test_permission_tail_is_not_a_hypothetical(self):
        self.assertIn("habit:seat",self.turn("I should like to sit, if I may.")[1]["retrieved"])
        self.assertIn("habit:stay",self.turn("Would you mind if I stay a while?")[1]["retrieved"])

    def test_previous_default_path_continues(self):
        for q in ("I borrowed a brass ophthalmoscope.","What did I borrow?"):
            newer=self.turn(q)[0]
            if not hasattr(self,"old"):
                self.old=OrdinaryVisit(Individual(),"visitor")
            self.assertEqual(newer,self.old.turn(q)[0])

if __name__=="__main__":
    unittest.main()
