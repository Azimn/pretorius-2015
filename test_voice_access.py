import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_conversation_graphs import ACCESS_POINTS


class VoiceAccess(unittest.TestCase):
    def test_direct_requests(self):
        for prompt, graph in [
            ("What do you think of photographs?", "photo_frame"),
            ("Let us discuss the clock.", "clock_reliability"),
            ("What is your opinion of dreams?", "dream_inquiry"),
            ("Could we discuss annotations in books?", "book_mistake"),
        ]:
            with self.subTest(prompt=prompt):
                visit = RecollectionVisit(Individual(), "Guest")
                reply, trace = visit.turn(prompt)
                self.assertEqual(reply, ACCESS_POINTS[graph]["introduction"])
                self.assertEqual(visit.graphs.active, (graph, "root"))
                self.assertEqual(trace["calls"], 0)

    def test_long_story(self):
        reply, trace = RecollectionVisit(Individual(), "Guest").turn("I have a long story.")
        self.assertEqual(trace["route"], "social_repertoire")
        self.assertIn("leisure", reply)

    def test_no_inferred_subject(self):
        for raw in ('He asked, "What do you think of photographs?"',
                    "Let us discuss the clock and dreams.", "Let us discuss a stranger's photographs."):
            visit = RecollectionVisit(Individual(), "Guest")
            visit.turn(raw)
            self.assertFalse(visit.graphs.active)
