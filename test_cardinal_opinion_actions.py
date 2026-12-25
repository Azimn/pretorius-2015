"""Fixed development regression cases for Cardinal opinion action salvage.
These are not a fresh response-conditioned conversation.
"""
import unittest
from pach import Individual
from pach_opinions500 import VersatileOpinionVisit, REJOINDERS, keyed
from pach_unified import RecollectionVisit


class CardinalOpinionActions(unittest.TestCase):
    def visit(self, cls=VersatileOpinionVisit):
        return cls(Individual(), "cardinal-opinion-test")

    def speak(self, v, text):
        n = len(v.history)
        reply, trace = v.turn(text)
        self.assertEqual(len(v.history), n + 1)
        self.assertEqual(v.history[-1], (text, reply))
        self.assertEqual(trace["calls"], 0)
        return reply, trace

    def test_challenge_uses_available_authored_explanation_once(self):
        v = self.visit()
        self.speak(v, "What do you think of mistaking precision for accuracy?")
        reply, trace = self.speak(v, "I disagree.")
        self.assertEqual(reply, REJOINDERS[keyed("mistaking precision for accuracy"), "why"])
        self.assertEqual(trace["route"], "opinion500")
        self.assertNotEqual(self.speak(v, "I disagree.")[0], reply)

    def test_exhausted_challenge_solicits_once_and_retains_topic(self):
        v = self.visit(RecollectionVisit)
        self.speak(v, "What do you think of mistaking precision for accuracy?")
        self.speak(v, "I disagree.")
        reply, trace = self.speak(v, "I'm not convinced.")
        self.assertEqual(reply, "What is your objection, precisely?")
        self.assertIn("solicit_reason", trace["retrieved"][0])
        reply, trace = self.speak(v, "My gauge gives the same reading every time.")
        self.assertIn("another instrument", reply)
        self.assertEqual(trace["route"], "opinion500")

    def test_solicitation_does_not_loop_or_survive_release(self):
        for interruption in ("I disagree.", "Please drop the subject.", "May I open the window?"):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of mistaking precision for accuracy?")
            self.speak(v, "I disagree.")
            self.speak(v, "I disagree.")
            reply, _ = self.speak(v, interruption)
            self.assertNotEqual(reply, "What is your objection, precisely?")
            reply, _ = self.speak(v, "I disagree.")
            self.assertNotEqual(reply, "What is your objection, precisely?")

    def test_reason_in_disagreement_reaches_existing_contextual_rejoinder(self):
        v = self.visit()
        self.speak(v, "What do you think of using the same apparatus twice?")
        reply, trace = self.speak(v, "I disagree because repetition is evidence.")
        self.assertEqual(reply, "Certainly. It is evidence of consistency. I should still like to know what the instrument is consistent about.")
        self.assertEqual(trace["route"], "opinion500")
        self.assertIn("context_", trace["retrieved"][0])
        why, trace = self.speak(v, "Why?")
        self.assertEqual(why, REJOINDERS[keyed("using the same apparatus twice"), "why"])

    def test_no_generic_rejoinder_for_unrecognized_or_reported_reason(self):
        for text in ("I disagree because my shoes are uncomfortable.",
                     "I disagree because repetition is evidence?"):
            with self.subTest(text=text):
                v = self.visit()
                self.speak(v, "What do you think of using the same apparatus twice?")
                _, trace = self.speak(v, text)
                self.assertFalse(any("context_" in key for key in trace.get("retrieved", [])))

    def test_reported_reason_reuses_grounded_reply_without_rewriting_history(self):
        for statement in ("She said, 'I disagree because repetition is evidence.'",
                          "My colleague thinks consistency is evidence."):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of using the same apparatus twice?")
            reply, trace = self.speak(v, statement)
            self.assertIn("evidence of consistency", reply)
            self.assertEqual(trace["route"], "opinion500")
            self.assertIn("faithful", self.speak(v, "Why?")[0])
        for statement in ("She never said repetition is evidence.",
                          "My colleague said the train was late."):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of using the same apparatus twice?")
            _, trace = self.speak(v, statement)
            self.assertFalse(any("context_" in k for k in trace.get("retrieved", [])))

    def test_argument_ownership_correction_preserves_actual_topic(self):
        topic = keyed("using the same apparatus twice")
        for correction in ("No, that was her argument, not mine.",
                           "Actually, it was his view, not mine.",
                           "That is their claim, not mine."):
            with self.subTest(correction=correction):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                self.speak(v, "I disagree because repetition is evidence.")
                reply, trace = self.speak(v, correction)
                self.assertIn("not take it for your opinion", reply)
                self.assertIn("ownership_correction", trace["retrieved"][0])
                self.assertEqual(v.bank_topic, topic)
                reply, trace = self.speak(v, "What do you think of it?")
                self.assertEqual(reply, REJOINDERS[topic, "why"])
                self.assertEqual(trace["route"], "opinion500")

    def test_reported_argument_verdict_reuses_unused_reason(self):
        topic = keyed("using the same apparatus twice")
        for question in ("What do you make of her argument?",
                         "Would you agree with her?",
                         "What do you think of that?"):
            with self.subTest(question=question):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                self.speak(v, "She said, 'I disagree because repetition is evidence.'")
                reply, trace = self.speak(v, question)
                self.assertEqual(reply, REJOINDERS[topic, "why"])
                self.assertEqual(trace["route"], "opinion500")
                self.assertNotEqual(self.speak(v, question)[0], reply)

    def test_indirect_argument_reuses_existing_reason_family(self):
        topic = keyed("using the same apparatus twice")
        for argument, question in (
            ("My friend believes identical measurements establish its accuracy.", "Would you agree with her?"),
            ("He says matching figures confirm that our gauge is reliable.", "What do you make of his claim?"),
            ("They think consistent results demonstrate the meter is correct.", "Do you agree with them?"),
            ("My colleague thinks repeated readings prove the instrument is sound.", "Would you agree with him?"),
        ):
            # The report itself is never rewritten in recorded history.
            with self.subTest(argument=argument):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                reply, trace = self.speak(v, argument)
                self.assertIn("evidence of consistency", reply)
                self.assertIn("context_1", trace["retrieved"][0])
                self.assertEqual(v.bank_topic, topic)
                reply, trace = self.speak(v, question)
                self.assertEqual(reply, REJOINDERS[topic, "why"])

    def test_indirect_argument_scope_and_negation(self):
        for argument in (
            "He says matching readings do not prove the instrument is accurate.",
            "She thinks repeated readings might prove the instrument is sound.",
            "My colleague believes identical measurements prove the train is late.",
            "She never said repeated readings prove the instrument is sound.",
            "If he says matching readings confirm the gauge is reliable.",
            "My friend believes matching results show the instrument is accurate, but I lost my father.",
        ):
            with self.subTest(argument=argument):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                _, trace = self.speak(v, argument)
                self.assertFalse(any("context_1" in k for k in trace.get("retrieved", [])))
        v = self.visit(RecollectionVisit)
        self.speak(v, "What do you think of using the same apparatus twice?")
        self.speak(v, "Please drop the subject.")
        _, trace = self.speak(v, "He says matching readings prove the gauge is accurate.")
        self.assertFalse(any("context_1" in k for k in trace.get("retrieved", [])))

    def test_ownership_correction_requires_previous_delivered_argument(self):
        for interruption in ("Please drop the subject.", "May I open the window?",
                             "She never said repetition is evidence."):
            with self.subTest(interruption=interruption):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                self.speak(v, "I disagree because repetition is evidence.")
                self.speak(v, interruption)
                _, trace = self.speak(v, "No, that was her argument, not mine.")
                self.assertFalse(any("ownership_correction" in k for k in trace.get("retrieved", [])))
        for statement in ("She said, 'That was her argument, not mine.'",
                          "Suppose that was her argument, not mine.",
                          "Was that her argument, not mine?",
                          "No, that was my argument, not hers."):
            with self.subTest(statement=statement):
                v = self.visit(RecollectionVisit)
                self.speak(v, "What do you think of using the same apparatus twice?")
                self.speak(v, "I disagree because repetition is evidence.")
                _, trace = self.speak(v, statement)
                self.assertFalse(any("ownership_correction" in k for k in trace.get("retrieved", [])))

    def test_release_and_unrelated_turns_do_not_reactivate_opinion(self):
        for interruption in ("Please drop the subject.", "May I open the window?"):
            with self.subTest(interruption=interruption):
                v = self.visit()
                self.speak(v, "What do you think of mistaking precision for accuracy?")
                self.speak(v, interruption)
                reply, trace = self.speak(v, "I disagree.")
                self.assertNotEqual(reply, REJOINDERS[keyed("mistaking precision for accuracy"), "why"])

    def test_clarification_recovers_grounded_reason_or_releases(self):
        for objection in ("I disagree because the room is cold.",
                          "I disagree because my shoes are uncomfortable."):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of using the same apparatus twice?")
            reply, trace = self.speak(v, objection)
            self.assertEqual(reply, "How does that bear on the matter?")
            self.assertIn("clarify_reason", trace["retrieved"][0])
            reply, trace = self.speak(v, "Repetition is evidence.")
            self.assertIn("evidence of consistency", reply)
            self.assertEqual(trace["route"], "opinion500")
        for interruption in ("Please drop the subject.", "May I open the window?"):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of using the same apparatus twice?")
            self.speak(v, "I disagree because my shoes are uncomfortable.")
            self.speak(v, interruption)
            _, trace = self.speak(v, "Repetition is evidence.")
            self.assertFalse(any("context_" in key for key in trace.get("retrieved", [])))

    def test_selected_window_reason_and_expiry(self):
        for question in ("Why?", "Why only a little?", "Why not all the way?"):
            v = self.visit(RecollectionVisit)
            self.speak(v, "What do you think of mistaking precision for accuracy?")
            self.speak(v, "May I open the window?")
            reply, trace = self.speak(v, question)
            self.assertEqual(reply, "A little fresh air will do. I have no desire for a draught.")
            self.assertIn("habit:air_open_reason", trace["retrieved"])
            _, trace = self.speak(v, "Why?")
            self.assertNotIn("habit:air_open_reason", trace.get("retrieved", []))
        for opening, question in (
            ("May I close the window?", "Why?"),
            ("May I open the window?", "She asked, 'Why?'"),
            ("May I open the window?", "Why is precision not accuracy?"),
        ):
            v = self.visit(RecollectionVisit)
            self.speak(v, opening)
            _, trace = self.speak(v, question)
            self.assertNotIn("habit:air_open_reason", trace.get("retrieved", []))
        v = self.visit(RecollectionVisit)
        self.speak(v, "May I open the window?")
        self.speak(v, "Do you enjoy music?")
        _, trace = self.speak(v, "Why?")
        self.assertNotIn("habit:air_open_reason", trace.get("retrieved", []))

    def test_compound_reciprocity_preserves_disclosure(self):
        from pach_quality import reciprocal, BY_KEY
        previous = "Tell me, do you read much?"
        for raw in ("I prefer historical novels. What about you?",
                    "I enjoy detective fiction. And you?",
                    "I read books. How about you?"):
            move = reciprocal(raw, previous, set())
            self.assertIsNotNone(move)
            self.assertEqual(move.covered, (0, 1))
            self.assertIn(BY_KEY["reading_now"].speech, move.speech)
            self.assertFalse(move.speech.startswith(("Historical novels?", "Detective fiction?", "Books?")))
        self.assertIn("inconvenient facts", reciprocal("I prefer historical novels. What about you?", previous, set()).speech)
        for raw in ("He does not prefer historical novels. And you?",
                    "I do not like novels. And you?",
                    "I prefer novels. And you? Please stop."):
            self.assertIsNone(reciprocal(raw, previous, set()))
        self.assertIsNone(reciprocal("I prefer novels. And you?", "Very well.", set()))

    def test_explicit_preference_redirects_return_question(self):
        from pach_quality import reciprocal, BY_KEY
        previous = "Tell me, do you read much?"
        for raw in ("I prefer opera. And you?", "I enjoy jazz. What about you?",
                    "I listen to string quartets. How about you?"):
            move = reciprocal(raw, previous, set())
            self.assertIsNotNone(move)
            self.assertEqual(move.focus, "music")
            self.assertEqual(move.covered, (0, 1))
            self.assertIn(BY_KEY["music"].speech, move.speech)
            self.assertIsNone(reciprocal(raw, previous, {move.speech}))
        for raw in ("I do not like opera. And you?", "He prefers opera. And you?",
                    "I prefer tea. And you?"):
            self.assertIsNone(reciprocal(raw, previous, set()))
        self.assertIsNone(reciprocal("I prefer opera. And you?", "Very well.", set()))

    def test_reported_preference_return_question(self):
        from pach_quality import reciprocal, BY_KEY
        previous = "Tell me, do you read much?"
        for raw in ("He prefers historical novels. And you?",
                    "She enjoys detective fiction. What about you?",
                    "They read books. How about you?"):
            move = reciprocal(raw, previous, set())
            self.assertIsNotNone(move)
            self.assertEqual(move.covered, (0, 1))
            self.assertEqual(move.speech, "I see. " + BY_KEY["reading_now"].speech)
        for raw in ("He prefers opera. And you?", "She does not read books. And you?",
                    "He said he prefers novels. And you?"):
            self.assertIsNone(reciprocal(raw, previous, set()))

    def test_reciprocal_resolution_depends_on_actual_question(self):
        from pach_quality import reciprocal, BY_KEY
        from pach_gambit import GAMBITS
        for previous, key in (
            ("I haven't quite followed you. Tell me, do you read much?", "reading_now"),
            (GAMBITS["literature"][1], "reading_now"),
            (GAMBITS["music"][1], "music"),
        ):
            for question in ("And you?", "What about you?", "How about you?"):
                move = reciprocal(question, previous, set())
                self.assertIsNotNone(move)
                self.assertEqual(move.speech, BY_KEY[key].speech)
                self.assertEqual(move.focus, key)
                self.assertIsNone(reciprocal(question, previous, {move.speech}))
        for previous in ("Certainly. Open it a little.",
                         "Do you read much? We need not discuss it.",
                         "Were you close?", "What is your objection, precisely?"):
            self.assertIsNone(reciprocal("And you?", previous, set()))
        for question in ("She asked, 'And you?'", "I did not ask about you.",
                         "And you? Please drop the subject.", "And you have my coat?"):
            self.assertIsNone(reciprocal(question, GAMBITS["music"][1], set()))

    def test_combined_candidate_uses_native_opinion_path(self):
        v = self.visit(RecollectionVisit)
        self.speak(v, "What do you think of mistaking precision for accuracy?")
        reply, trace = self.speak(v, "I disagree.")
        self.assertEqual(reply, REJOINDERS[keyed("mistaking precision for accuracy"), "why"])
        self.assertEqual(trace["route"], "opinion500")


if __name__ == "__main__":
    unittest.main()
