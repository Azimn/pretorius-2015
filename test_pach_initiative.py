import unittest
from pach import Individual
from pach_private_life import BANK, PrivateLifeVisit
from pach_initiative import THREADS,inventory

class InitiativeTests(unittest.TestCase):
    def setUp(self):
        self.v=PrivateLifeVisit(Individual(),"visitor")
    def test_every_thread_and_each_branch(self):
        for row in THREADS:
            with self.subTest(topic=row["topic"]):
                r,t=self.v.turn("Choose a subject.")
                self.assertEqual(r,row["opening"])
                self.assertEqual(t["initiative_act"],"opening")
                self.assertEqual(BANK[row["topic"]].gate,0)
                for q,act in (("Interesting.","interest"),("Why?","reason"),("I disagree.","challenge"),("Go on.","ending")):
                    r,t=self.v.turn(q)
                    self.assertEqual(t["initiative_act"],act)
                    self.assertEqual(r,row[act])
                    self.assertEqual(t["calls"],0)
        r,t=self.v.turn("Choose a subject.")
        self.assertEqual(t["initiative_act"],"exhausted")
    def test_natural_backchannel(self):
        self.v.turn("Tell me about the queen.")
        r,t=self.v.turn("Interesting.")
        self.assertEqual(t["initiative_act"],"interest")
        self.assertIn("Queen",r)
    def test_decline_not_repeated(self):
        self.v.turn("Choose a subject.")
        _,t=self.v.turn("Never mind.")
        self.assertEqual(t["initiative_act"],"decline")
        r,t=self.v.turn("Choose a subject.")
        self.assertNotIn("queen_shelter",t["retrieved"][0])
    def test_direct_pivot_clears(self):
        self.v.turn("Choose a subject.")
        _,t=self.v.turn("Do you like trains?")
        self.assertEqual(t["route"],"private_life")
        self.assertIsNone(self.v.initiative.active)
    def test_quoted_and_sensitive(self):
        self.v.turn("Are you gay?")
        _,t=self.v.turn("Interesting.")
        self.assertNotEqual(t["route"],"initiative")
        _,t=self.v.turn('He said, "Choose a subject."')
        self.assertNotEqual(t["route"],"initiative")
    def test_specific_rejoinders(self):
        self.v.turn("Choose a subject.")
        r,t=self.v.turn("What did she use?")
        self.assertIn("Torn scraps",r)
        self.assertTrue(t["initiative_act"].startswith("initiative.local."))
        self.assertEqual(t["calls"],0)
    def test_story_request_clears_initiative(self):
        self.v.turn("Choose a subject.")
        _,t=self.v.turn("Tell me a story.")
        self.assertIsNone(self.v.initiative.active)
        self.assertEqual(t["route"],"private_life")
    def test_inventory(self):
        self.assertEqual(inventory()["initiative_openings"],41)
        self.assertEqual(inventory()["initiative_local_branches"],164)
        self.assertEqual(inventory()["initiative_specific_rejoinders"],56)
if __name__=="__main__":
    unittest.main()
