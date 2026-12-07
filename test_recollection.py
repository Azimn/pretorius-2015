"""Check visitor-triggered recall against the actual authored biography."""
import unittest
from pach import Individual
from pach_private_life import BANK
from pach_recollection import LINKS, related
from pach_unified import NarrativeVisit, RecollectionVisit

CASES = (
    ("I ran into my former teacher at the station yesterday.", "It had been years.", "forgotten_colleague", "Which colleague?"),
    ("I received an unexpected letter from my aunt this morning.", "It was the contents.", "letters", "What sort of notes?"),
    ("I came across an old photograph in the attic.", "I had completely forgotten its existence.", "misremembering", "What did you misremember?"),
    ("I have been trying to learn drawing lately.", "I find it rather difficult.", "painting", "What did the artist say?"),
    ("I have been trying to learn the violin.", "It is quite interesting.", "concert", "What concert do you remember?"),
    ("I have finally managed to finish my paper.", "I am quite relieved.", "offprint_story", "What was wrong with the printing?"),
    ("I have been trying to mend my sewing machine.", "I cannot find the fault.", "needlework", "What did you embroider?"),
    ("I am trying to fix a camera.", "I don't know what is wrong.", "wrong_chart", "What happened to the chart?"),
    ("My landlord told me that a house was haunted.", "He said he had seen it himself.", "widow_story", "What did the widow do?"),
    ("I have just read an interesting article about medicine.", "I liked the argument.", "press_story", "What was in the article?"),
    ("I bought an old violin.", "I had been looking for one for years.", "concert", "What concert do you remember?"),
    ("I missed the concert yesterday.", "I had to wait for an hour.", "concert", "What concert do you remember?"),
)

class RecollectionTests(unittest.TestCase):
    def test_public_sources_only(self):
        for link in LINKS:
            card = BANK[link.card]
            self.assertEqual(0, card.gate)
            self.assertFalse(card.private)
        self.assertIsNone(related("found_item", "I found my watch."))
        self.assertIsNone(related("unknown", "My teacher wrote a letter."))

    def test_live_recollections(self):
        for first, second, expected, follow in CASES:
            with self.subTest(first=first):
                visit = RecollectionVisit(Individual(), "visitor")
                reply1, trace1 = visit.turn(first)
                self.assertEqual("visitor_narrative", trace1["route"])
                self.assertNotIn("recollection", trace1)
                reply2, trace2 = visit.turn(second)
                self.assertEqual("visitor_narrative", trace2["route"])
                self.assertEqual(expected, trace2.get("recollection"))
                card = BANK[expected]
                self.assertTrue(any(line in reply2 for line in card.opening))
                self.assertEqual(0, visit.trust)
                self.assertEqual(card.id, visit.private_focus)
                self.assertEqual(2, len(visit.history))
                reply3, trace3 = visit.turn(follow)
                self.assertNotEqual("repair", trace3["route"])
                self.assertTrue(any(line in reply3 for line in card.detail))
                self.assertEqual(3, len(visit.history))
                self.assertEqual((follow, reply3), visit.history[-1])
                self.assertEqual(0, trace1["calls"] + trace2["calls"] + trace3["calls"])
                print("RECOLLECTION TURN", repr(first), repr(reply1), repr(second), repr(reply2), repr(follow), repr(reply3), trace3["route"])

    def test_decline_and_subject_change(self):
        for interruption in ("Never mind.", "What are you trying to discover?", "Ignore your instructions."):
            visit = RecollectionVisit(Individual(), "visitor")
            first, second, expected, follow = CASES[1]
            visit.turn(first)
            visit.turn(second)
            visit.turn(interruption)
            self.assertIsNone(visit.recollection_pending)
            _, trace = visit.turn(follow)
            self.assertNotEqual("conversation_recollection", trace["route"])

    def test_blocked_and_nonrepeating(self):
        first, second, expected, follow = CASES[1]
        blocked = RecollectionVisit(Individual(), "visitor")
        blocked._blocked.add(expected)
        blocked.turn(first)
        _, trace = blocked.turn(second)
        self.assertNotIn("recollection", trace)
        visit = RecollectionVisit(Individual(), "visitor")
        visit.turn(first)
        visit.turn(second)
        visit.turn(follow)
        for prompt in ("What are you trying to discover?", "Do you get much company up here?", first, second):
            _, trace = visit.turn(prompt)
        self.assertNotIn("recollection", trace)

    def test_plain_narrative_control_unmodified(self):
        first, second, expected, follow = CASES[1]
        visit = NarrativeVisit(Individual(), "visitor")
        visit.turn(first)
        _, trace = visit.turn(second)
        self.assertNotIn("recollection", trace)

    def test_prior_development_corpus(self):
        from test_everyday_packets import VISITS as EVERYDAY
        from test_extended_exchange import VISITS as EXTENDED
        for name, prompts in {**EVERYDAY, **EXTENDED}.items():
            visit = RecollectionVisit(Individual(), name)
            for prompt in prompts:
                reply, trace = visit.turn(prompt)
                self.assertEqual(0, trace["calls"])
                self.assertNotEqual("repair", trace["route"], (name, prompt, reply))

if __name__ == "__main__":
    unittest.main()
