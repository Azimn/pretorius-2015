import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class ScientificSourceTests(unittest.TestCase):
    def start(self):
        v = RecollectionVisit(Individual(), "Guest")
        v.turn("The needle moved.")
        return v

    def test_basis(self):
        for phrase, basis, verdict in [
            ("She observed it herself", "reported_separate", "Encouraging"),
            ("They were repeating my account.", "reported_derivative", "no established"),
            ("He observed it himself.", "reported_separate", "Encouraging"),
            ("He was repeating my account.", "reported_derivative", "no established"),
            ("I do not know whether he saw it.", "unknown", "no established"),
        ]:
            with self.subTest(phrase=phrase):
                v = self.start()
                v.turn("My assistant says the needle moved.")
                self.assertEqual(v.turn(phrase)[1]["reported_basis"], basis)
                reply, trace = v.turn("Does that prove it?")
                self.assertIn(verdict, reply)
                self.assertFalse(trace["verified_fact"])
                self.assertEqual(trace["calls"], 0)
                self.assertEqual(v.history[-1][1], reply)

    def test_conflict(self):
        v = self.start()
        v.turn("My assistant says the needle did not move.")
        v.turn("He observed it himself.")
        self.assertIn("reconcile", v.turn("Does that prove it?")[0])

    def test_expiry(self):
        for interruption in ("Do you like cats?", "Never mind.", "No more questions."):
            v = self.start()
            v.turn("My assistant says the needle moved.")
            v.turn(interruption)
            self.assertNotEqual(v.turn("He observed it himself.")[1]["route"], "scientific_attribution")

    def test_other_subject_and_quote(self):
        for phrase in ('My assistant says the bell rang.', 'My assistant says "the needle moved."'):
            self.assertNotEqual(self.start().turn(phrase)[1]["route"], "scientific_attribution")
