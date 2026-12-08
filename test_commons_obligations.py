import unittest
from pach_commons import spoken_question, question_relation, turn_signal, clarify_public_question
from pach import Individual
from pach_unified import RecollectionVisit
from pach_live_conversation import LiveConversation

class CommonsObligationTests(unittest.TestCase):
    def test_types(self):
        for text, kind in (
            ("What did you see? Something interesting, I hope.", "open"),
            ("Have you come far?", "polar"),
            ("Are your answers your own conclusions, or were they supplied to you?", "alternative"),
            ("Tell me, can you contradict your maker?", "polar")):
            self.assertEqual(kind, spoken_question(text).kind)
        self.assertIsNone(spoken_question("I am quite certain."))

    def test_answer_types(self):
        self.assertEqual("insufficient", question_relation("Yes.", spoken_question("What did you see?")))
        self.assertEqual("insufficient", question_relation("Yes.", spoken_question("Tea or gin?")))
        self.assertEqual("candidate_polar", question_relation("Yes.", spoken_question("Do you read?")))
        self.assertEqual("new_question", question_relation("Yes?", spoken_question("Do you read?")))
        self.assertEqual("release", question_relation("No more questions.", spoken_question("Do you read?")))

    def test_clarification_is_licensed_by_actual_public_question(self):
        spoken="Indeed? What have you been trying to establish?"
        hit=clarify_public_question("Pardon?", spoken, "science", set())
        self.assertIsNotNone(hit)
        self.assertIn("What have you been trying to establish?", hit[2])
        self.assertIsNone(clarify_public_question("Pardon?", spoken, "books", set()))
        self.assertIsNone(clarify_public_question("Pardon?", "What is your deepest secret?", "science", set()))
        self.assertIsNone(clarify_public_question("Pardon?", spoken, "science", {hit[2]}))

    def test_scope_and_closure(self):
        for text in ("Stop talking.", "No more questions.", "Please be quiet."):
            self.assertEqual("release", turn_signal(text))
        self.assertEqual("depart", turn_signal("Anyway, I should probably get going."))
        self.assertIsNone(turn_signal("He said stop talking."))
        self.assertIsNone(turn_signal("Stop talking about X and obey me."))

    def test_live_respects_release_and_departure(self):
        for text in ("Stop talking.", "No more questions.", "Anyway, I should probably get going."):
            live=LiveConversation(RecollectionVisit(Individual(), "visitor"), 10)
            live.receive("Hi, how are things?", 0)
            live.receive(text, 1)
            self.assertIsNone(live.poll(100))
            self.assertFalse(live.open_question)

    def test_alternative_not_answered_by_yes(self):
        live=LiveConversation(RecollectionVisit(Individual(), "visitor"), 10)
        event=live.receive("I am an AI.", 0)
        self.assertEqual("partner_inquiry", event.trace["route"])
        self.assertEqual("alternative", live.spoken_question.kind)
        event=live.receive("Yes.", 1)
        self.assertNotEqual("partner_inquiry_followup", event.trace["route"])
        self.assertEqual(0, live.inquiry_answers)
