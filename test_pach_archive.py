import unittest

from pach import Individual
from pach_archive import EVENTS, CUES, PUBLIC, EPISODE_TOPICS, count_rules
from pach_private_life import PrivateLifeVisit

class ArchiveRecallTests(unittest.TestCase):
    def setUp(self):
        self.v=PrivateLifeVisit(Individual(),"visitor")

    def test_archive_inventory(self):
        self.assertEqual(len(EVENTS),450)
        self.assertTrue(PUBLIC <= EVENTS.keys())
        self.assertTrue(all(e.speech and all(s.strip() for s in e.speech) for e in EVENTS.values()))
        self.assertEqual(count_rules()["event_opening_routes"],450)
        self.assertGreater(count_rules()["event_continuation_routes"],900)

    def test_actual_recall_and_followup(self):
        r,t=self.v.turn("Tell me about the empty specimen drawer.")
        self.assertEqual(t["route"],"archive_recall")
        self.assertEqual(r,EVENTS["E01-001"].speech[0])
        self.assertEqual(t["calls"],0)
        r,t=self.v.turn("What happened next?")
        self.assertEqual(r,EVENTS["E01-001"].speech[1])
        r,t=self.v.turn("When was that?")
        self.assertIn("1860",r)
        self.assertEqual(t["recall_act"],"date")

    def test_cue(self):
        r,t=self.v.turn("Do you remember the second brass key?")
        self.assertEqual(t["route"],"archive_recall")
        self.assertIn("E01-001",t["retrieved"][0])

    def test_guarded_cold_request(self):
        _,t=self.v.turn("Tell me about the door left unlatched.")
        self.assertEqual(t["recall_act"],"guarded")
        self.assertEqual(t["retrieved"],[])
        self.assertIsNone(self.v.archive_recall.active)

    def test_trust_alone_is_insufficient(self):
        self.v.trust=4
        _,t=self.v.turn("Tell me about the door left unlatched.")
        self.assertEqual(t["recall_act"],"guarded")

    def test_context_and_trust(self):
        self.v.trust=4
        self.v.turn("Who was Theodor?")
        self.v.turn("Tell me more.")
        r,t=self.v.turn("Tell me about the door left unlatched.")
        self.assertEqual(t["recall_act"],"opening")
        self.assertEqual(r,EVENTS["E16-003"].speech[0])

    def test_pivot_and_quote(self):
        self.v.turn("Tell me about the empty specimen drawer.")
        self.v.turn("Do you like cats?")
        _,t=self.v.turn("What happened next?")
        self.assertNotEqual(t["route"],"archive_recall")
        _,t=self.v.turn('She asked, "Tell me about the empty specimen drawer."')
        self.assertNotEqual(t["route"],"archive_recall")

    def test_release_and_pressure(self):
        self.v.turn("Tell me about the empty specimen drawer.")
        _,t=self.v.turn("Never mind.")
        self.assertEqual(t["recall_act"],"release")
        self.v.turn("Tell me about the empty specimen drawer.")
        _,t=self.v.turn("I insist.")
        self.assertEqual(t["recall_act"],"pressure")
        _,t=self.v.turn("Tell me about the empty specimen drawer.")
        self.assertEqual(t["recall_act"],"guarded")

    def test_all_episodes_have_conversational_anchor(self):
        from pach_private_life import BANK
        self.assertTrue(set(EPISODE_TOPICS) <= BANK.keys())
        covered = {episode for episodes in EPISODE_TOPICS.values() for episode in episodes}
        self.assertTrue({e.episode for e in EVENTS.values()} <= covered)

    def test_guarded_episode_can_be_reached_from_related_topic(self):
        self.v.trust=4
        self.v.turn("Do you like teaching?")
        self.v.turn("Tell me more.")
        r,t=self.v.turn("Tell me about the ink that wasn't mine.")
        self.assertEqual(t["recall_act"],"opening")
        self.assertEqual(r,EVENTS["E09-002"].speech[0])

    def test_unrelated_topic_does_not_grant_access(self):
        self.v.trust=4
        self.v.turn("Do you like cats?")
        self.v.turn("Tell me more.")
        _,t=self.v.turn("Tell me about the door left unlatched.")
        self.assertEqual(t["recall_act"],"guarded")

    def test_example_opens_known_story_without_title(self):
        self.v.turn("Your miniatures are beautiful.")
        r,t=self.v.turn("Has anything like that happened to you?")
        self.assertEqual(t["recall_act"],"example")
        event=self.v.archive_recall.active
        self.assertIn(event,PUBLIC)
        self.assertEqual(r,EVENTS[event].speech[0])

    def test_contextual_people_and_place(self):
        self.v.turn("Tell me about the empty specimen drawer.")
        r,t=self.v.turn("Who was there?")
        self.assertIn("Kappel",r)
        self.assertEqual(t["recall_act"],"people")
        r,t=self.v.turn("Where was that?")
        self.assertIn("Ingolstadt",r)
        self.assertEqual(t["recall_act"],"place")
        self.assertEqual(self.v.archive_recall.position,0)

    def test_example_never_discloses_guarded_story(self):
        self.v.trust=4
        self.v.turn("Who was Theodor?")
        self.v.turn("Tell me more.")
        _,t=self.v.turn("Has anything like that happened to you?")
        if t["route"]=="archive_recall":
            self.assertIn(self.v.archive_recall.active,PUBLIC)

    def test_existing_personal_route_wins(self):
        _,t=self.v.turn("Tell me about the queen.")
        self.assertEqual(t["route"],"private_life")

if __name__ == "__main__":
    unittest.main()
