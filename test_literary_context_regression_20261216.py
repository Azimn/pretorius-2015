"""Development regression, not fresh interview evidence.
Prior runtime receipt: 49764437801; base 951be6e.
Tests preserve actual spoken-question ownership and existing public route.
"""
import unittest
from pach_commons import recover, spoken_question, question_relation

class LiteraryContextRegression(unittest.TestCase):
    def test_existing_question_ownership(self):
        hit = recover("I enjoy novels and old travel journals.", "", None, set())
        self.assertIsNotNone(hit)
        _, topic, reply = hit
        self.assertEqual("books", topic)
        self.assertEqual("open", spoken_question(reply).kind)
        self.assertEqual("insufficient", question_relation("Yes.", spoken_question(reply)))
        self.assertEqual("release", question_relation("Drop the subject.", spoken_question(reply)))

    def test_existing_preference_exclusions(self):
        for raw in ("My sister enjoys novels.", "I do not enjoy novels.",
                    'He said "I enjoy novels."', "Do you enjoy novels?"):
            with self.subTest(raw=raw):
                self.assertIsNone(recover(raw, "", None, set()))

    def test_followthrough_gap(self):
        # Qualification probe: do not count this as a live interview.
        # A meaningful answer must be selected from existing authored material.
        hit = recover("I enjoy novels and old travel journals.", "", None, set())
        _, topic, reply = hit
        for raw in ("I like the characters.", "Mostly the people in them.",
                    "I enjoy seeing how the characters change."):
            with self.subTest(raw=raw):
                result = recover(raw, reply, topic, {reply})
                print("LITERARY_FOLLOWTHROUGH", repr(raw), repr(result), flush=True)
                self.assertIsNotNone(result, "Existing Commons follow-through is missing")
                self.assertNotEqual(reply, result[2])
                self.assertIsNone(recover(raw, "", None, set()))

    def test_integrated_question_answer(self):
        from pach import Individual
        from pach_unified import RecollectionVisit
        v = RecollectionVisit(Individual(), "visitor")
        raw = "I enjoy novels and old travel journals."
        reply, trace = v.turn(raw)
        print("LITERARY_RUNTIME", repr(raw), repr(reply), repr(trace), flush=True)
        self.assertEqual("What appeals to you about those?", spoken_question(reply).text)
        self.assertEqual(0, trace["calls"])
        # Select a relevant visitor answer after observing the actual question.
        raw = "Chiefly the people in them."
        reply, trace = v.turn(raw)
        print("LITERARY_RUNTIME", repr(raw), repr(reply), repr(trace), flush=True)
        self.assertEqual("A character is most interesting when his conduct surprises us without ceasing to be credible.", reply)
        self.assertEqual(0, trace["calls"])
        self.assertNotEqual("repair", trace["route"])
        self.assertEqual((raw, reply), v.history[-1])

        # Development probe chosen after reading the actual CI reply in
        # 49822827867, job 153509634445. This reconstructs the two-turn
        # prefix; it is not an uninterrupted fresh interview.
        raw = "Must a character change to be interesting?"
        reply, trace = v.turn(raw)
        print("LITERARY_NEXT_PROBE", repr(raw), repr(reply), repr(trace), flush=True)
        self.assertEqual("Not necessarily. A man may remain quite himself while the circumstances in which we see him alter considerably.", reply)
        self.assertNotEqual("repair", trace["route"])
        self.assertEqual(0, trace["calls"])
        self.assertEqual((raw, reply), v.history[-1])


        # Chosen after observing the actual third reply in run 49846526430.
        # Reconstructed prefix, not a fresh uninterrupted interview.
        raw = "But surely circumstances can change a man's convictions?"
        reply, trace = v.turn(raw)
        print("LITERARY_CONVICTION_PROBE", repr(raw), repr(reply), repr(trace), flush=True)
        self.assertEqual("Certainly. I did not say that a man cannot change, only that a novelist need not insist upon it.", reply)
        self.assertNotEqual("repair", trace["route"])
        self.assertEqual(0, trace["calls"])
        self.assertEqual((raw, reply), v.history[-1])


    def test_literary_change_scope(self):
        previous = "A character is most interesting when his conduct surprises us without ceasing to be credible."
        for raw in ("Must a character change to be interesting?",
                    "Do characters have to develop to remain compelling?",
                    "Does the protagonist have to evolve to be worth reading about?"):
            hit = recover(raw, previous, "books", set())
            self.assertEqual("literary_change", hit[0])
            self.assertIsNone(recover(raw, previous, "science", set()))
            self.assertIsNone(recover(raw, "", "books", set()))
            self.assertIsNone(recover(raw, previous, "books", {hit[2]}))
        for raw in ('She asked "Must a character change to be interesting?"',
                    "Must a character not change to be interesting?",
                    "Must a character change to be interesting",
                    "Must the apparatus change to be interesting?"):
            self.assertIsNone(recover(raw, previous, "books", set()))


    def test_concession_scope(self):
        previous = "Not necessarily. A man may remain quite himself while the circumstances in which we see him alter considerably."
        for raw in ("But surely circumstances can change a man's convictions?",
                    "Could events alter his beliefs?",
                    "Surely experience can change one's principles?"):
            hit = recover(raw, previous, "books", set())
            self.assertEqual("literary_concession", hit[0])
            self.assertIsNone(recover(raw, previous, "science", set()))
            self.assertIsNone(recover(raw, "", "books", set()))
            self.assertIsNone(recover(raw, previous, "books", {hit[2]}))
        for raw in ("Circumstances cannot change his beliefs?",
                    'She asked "Could events alter his beliefs?"',
                    "Could events alter his beliefs? Drop the subject.",
                    "Could events alter his beliefs"):
            self.assertIsNone(recover(raw, previous, "books", set()))

if __name__ == "__main__":
    unittest.main()
