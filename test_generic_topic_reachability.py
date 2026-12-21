import unittest
from dataclasses import replace

from topic_reachability import TopicEntry, TopicState, select, is_reachable
from pach import Individual
from pach_private_life import BANK
from pach_public_thread import named_public_topic
from pach_unified import RecollectionVisit
from pach_conversation_graphs import select_edge, GRAPHS, EDGES


class GenericReachabilityTests(unittest.TestCase):
    def test_unrelated_synthetic_subjects_use_same_selector(self):
        subjects = ("mushroom taxonomy", "spaceport schedules", "furniture restoration")
        entries = [TopicEntry((subject, key), subject, (subject, key),
                              keys=frozenset({key}) if key else frozenset())
                   for subject in subjects for key in ("first", "second", "")]
        for subject in subjects:
            state = TopicState(subject, frozenset({"second"}))
            ident = (subject, "second")
            self.assertEqual(select(entries, state).ident, ident)
            self.assertTrue(is_reachable(ident, entries, state))
            self.assertEqual(select(entries, replace(state, keys=frozenset())).ident,
                             (subject, ""))
            for other in entries:
                if other.ident != ident:
                    self.assertFalse(is_reachable(other.ident, entries, state))
            self.assertIsNone(select(entries, replace(state, allowed=False)))

    def test_permissions_consumption_recent_priority_and_ties(self):
        state = TopicState("topic", frozenset({"heard"}), frozenset({"spent"}),
                           frozenset({"said"}))
        base = TopicEntry("base", "topic", "base")
        local = TopicEntry("local", "topic", "local", keys=frozenset({"heard"}))
        for unavailable in (replace(local, enabled=False), replace(local, matched=False),
                            replace(local, once="spent"), replace(local, response="said"),
                            replace(local, keys=frozenset({"unheard"}))):
            self.assertEqual(select([base, unavailable], state), base)
        self.assertEqual(select([base, local], state), local)
        tie = replace(local, ident="tie")
        self.assertIsNone(select([base, local, tie], state))
        self.assertEqual(select([base, local, replace(tie, priority=1)], state).ident, "tie")

    def test_named_public_stories_and_subsequent_questions(self):
        for key in ("glassware", "letters", "architecture", "railway_stations",
                    "pencils", "insects", "collecting", "religious_art", "handwriting",
                    "gardening"):
            with self.subTest(topic=key):
                v = RecollectionVisit(Individual(), "Guest")
                raw = "Could we talk about " + key.replace("_", " ") + "?"
                reply, trace = v.turn(raw)
                self.assertIn(reply, BANK[key].opening)
                self.assertEqual(trace["calls"], 0)
                first, trace = v.turn("Could you expand on that?")
                self.assertIn(first, BANK[key].detail)
                second, trace = v.turn("Could you go into a little more detail?")
                self.assertNotEqual(first, second)
                self.assertEqual(trace["calls"], 0)
                self.assertNotEqual(trace["route"], "repair")
                self.assertEqual(v.history[-1][1], second)

    def test_named_access_respects_boundaries(self):
        for label in ("Theodor", "interplanetary taxis"):
            self.assertIsNone(named_public_topic("Could we talk about "+label+"?", (), (), ()))
        self.assertIsNone(named_public_topic("Could we talk about glassware?", (), {"glassware"}, ()))
        self.assertIsNone(named_public_topic("Could we talk about gardening?", (), (), {"garden_correction"}))
        self.assertIsNone(named_public_topic("I meant glassware.", (), (), ()))

    def test_named_opinion_uses_same_public_registry(self):
        from pach_opinions500 import BANK as OPINIONS
        v = RecollectionVisit(Individual(), "Guest")
        speech, trace = v.turn("Could we talk about negative results?")
        self.assertEqual(speech, OPINIONS["negative results"].speech)
        self.assertNotEqual(trace["route"], "repair")
        self.assertNotEqual(v.turn("Could you expand on that?")[1]["route"], "repair")

    def test_graph_scope_and_permission(self):
        for graph in ("photo_frame", "garden_correction", "teacher_rival"):
            edges = EDGES[graph, "root"]
            target = edges[0][1]
            match = lambda p,e: e["id"] == target["id"]
            self.assertEqual(select_edge(graph, "root", match), target)
            self.assertIsNone(select_edge(graph, "root", match, allowed=False))
            self.assertIsNone(select_edge(graph, "unheard", match))

    def test_switch_and_stale_control(self):
        v = RecollectionVisit(Individual(), "Guest")
        v.turn("Do you enjoy painting?")
        v.turn("Could we talk about glassware?")
        self.assertIn(v.turn("Could you expand on that?")[0], BANK["glassware"].detail)
        for raw in ("Never mind.", "Where is Paris?"):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn("Could we talk about glassware?")
            v.turn(raw)
            self.assertNotIn(v.turn("Could you expand on that?")[0], BANK["glassware"].detail)
