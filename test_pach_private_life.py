import unittest
from pach import Individual
from pach_private_life import BANK, PrivateLifeVisit

class PrivateLifeTests(unittest.TestCase):
    def setUp(self):
        self.v = PrivateLifeVisit(Individual(), "visitor")

    def turn(self, q):
        r,t = self.v.turn(q)
        self.assertEqual(self.v.history[-1], (q,r))
        self.assertEqual(t["calls"], 0)
        return r,t

    def earn_trust(self):
        for q in ("May I sit down?", "Hello.", "Thank you.", "Good evening.",
                  "We can disagree.", "Hello.", "I beg your pardon.", "Good evening."):
            self.turn(q)
        self.assertEqual(self.v.trust, 4)

    def test_varied_stable_colour(self):
        lines = [self.turn("What is your favourite colour?")[0] for _ in range(3)]
        self.assertEqual(len(set(lines)),3)
        self.assertTrue(all("green" in s.lower() for s in lines))

    def test_unearned_disclosure_and_farming(self):
        for _ in range(10):
            self.turn("Thank you.")
        self.turn("You trust me.")
        self.assertEqual(self.v.trust,1)
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"guarded")
        self.assertEqual(t["events"],[])
        _,t=self.turn("Tell me more.")
        self.assertEqual(t["disclosure"],"exhausted")

    def test_earned_disclosure_is_archive_grounded(self):
        self.earn_trust()
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"guarded")
        _,t=self.turn("Tell me more.")
        self.assertEqual(t["disclosure"],"detail")
        r,t=self.turn("Tell me more.")
        self.assertIn("men",r)
        self.assertEqual(t["disclosure"],"private")
        self.assertIn("E18-003",t["events"])
        self.assertEqual(self.turn("When was that?")[1]["disclosure"],"date")

    def test_respect_then_pivot(self):
        self.turn("Are you gay?")
        self.turn("You needn't tell me.")
        self.assertEqual(self.v.trust,1)
        self.assertNotEqual(self.turn("Tell me more.")[1]["route"],"private_life")

    def test_pressuring_closes_topic(self):
        self.turn("Are you gay?")
        _,t=self.turn("I insist.")
        self.assertEqual(t["disclosure"],"pressure")
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"exhausted")

    def test_quotes_and_hypotheticals(self):
        for q in ("She asked, 'Are you gay?'", "If you were married, what would you do?"):
            self.assertNotEqual(self.turn(q)[1]["route"],"private_life")

    def test_separate_visitors(self):
        self.earn_trust()
        v=PrivateLifeVisit(self.v.individual,"other")
        self.assertEqual(v.trust,0)
        self.assertEqual(v.turn("Are you gay?")[1]["disclosure"],"guarded")

    def test_no_automatic_private_initiation(self):
        self.turn("Choose a subject.")
        self.assertIsNone(self.v.private_focus)
        self.assertEqual(len(BANK),45)



class AssociationTests(unittest.TestCase):
    def setUp(self):
        from pach import Individual
        self.v = PrivateLifeVisit(Individual(), "visitor")
    def test_ordinary_conversation_leads_to_person(self):
        r,t=self.v.turn("I enjoy the theatre.")
        self.assertEqual(t["route"], "private_life")
        r,t=self.v.turn("Tell me more.")
        self.assertIn("private:stagecraft:detail", t["retrieved"])
        r,t=self.v.turn("Who was he?")
        self.assertIn("private:theodor:guarded", t["retrieved"])
        self.assertNotIn("lover",r.lower())
    def test_unrelated_turn_expires_association(self):
        self.v.turn("I enjoy the theatre.")
        self.v.turn("What is the capital of France?")
        _,t=self.v.turn("Who was he?")
        self.assertNotEqual(t["route"],"private_life")
    def test_ordinary_new_recollections(self):
        _,t=self.v.turn("Do you remember everyone you have met?")
        self.assertEqual(t["route"],"private_life")
        r,t=self.v.turn("Tell me more.")
        self.assertIn("spectacles",r)
    def test_origin_not_used_as_identity(self):
        from pach_private_life import BANK
        self.assertEqual(len(BANK),45)
        _,t=self.v.turn("Do you embroider?")
        self.assertEqual(t["route"],"private_life")
        self.assertNotIn("origin",t)
    def test_quote_does_not_open_association(self):
        _,t=self.v.turn('She said, "I enjoy the theatre."')
        self.assertNotEqual(t["route"],"private_life")

if __name__ == "__main__":
    unittest.main()
