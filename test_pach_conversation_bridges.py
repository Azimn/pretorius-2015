"""Exercise semantic transitions in the actual visit dispatcher."""
import json
from pathlib import Path
import unittest
from pach import Individual
from pach_private_life import PrivateLifeVisit
from pach_conversation_graphs import GRAPHS,BRIDGES,ASSOCIATIVE
CASES=json.loads((Path(__file__).resolve().parent/"evaluation"/"bridge_cases.json").read_text(encoding="utf-8"))
class BridgeTests(unittest.TestCase):
    def new(self):
        return PrivateLifeVisit(Individual(),"visitor")
    def open(self,v,source):
        g=GRAPHS[source]
        if g["gate"]:
            v.trust=4
            v.turn({"jolivet_reserve":"Who was Jolivet?","theodor_choice":"Who was Theodor?","julian_independence":"Who was Julian?"}[source])
            v.turn("Tell me more.")
        _,t=v.turn(g["entry"][0]+".")
        self.assertEqual(t.get("graph_act"),"opening")
    def test_every_bridge(self):
        for c in CASES:
            with self.subTest(link=c["id"],source=c["from"],target=c["to"]):
                v=self.new()
                self.open(v,c["from"])
                if c["gate"]:
                    v.trust=4
                    cue={"affection_reflection":"Have you ever found that difficult?","press_pride":"Why did it bother you so much?"}[c["from"]]
                    v.turn(cue)
                r,t=v.turn(c["prompt"]+"?")
                self.assertEqual(t.get("bridge_id"),c["id"])
                self.assertEqual(t.get("bridge_to"),c["to"])
                self.assertEqual(v.graphs.active,(c["to"],"root"))
                self.assertEqual(t["calls"],0)
                g=GRAPHS[c["to"]]
                self.assertTrue(r)
    def test_queen_to_beauty_to_vanity_to_affection(self):
        v=self.new()
        self.open(v,"queen_house")
        for q,to in (("Why does beauty matter?","beauty_value"),("Isn't that just vanity?","vanity_reflection"),("Do you confuse admiration with affection?","affection_reflection")):
            _,t=v.turn(q)
            self.assertEqual(t.get("bridge_to"),to)
        self.assertEqual(len(v.graphs.suspended),3)
        _,t=v.turn("Back to the queen's house.")
        self.assertEqual(t.get("graph_act"),"resume")
        self.assertEqual(v.graphs.active,("queen_house","root"))
    def test_from_ordinary_anecdote(self):
        v=self.new()
        v.turn("Choose a subject.")
        _,t=v.turn("She should have a choice.")
        self.assertEqual(t.get("bridge_to"),"independence")
    def test_from_completed_graph(self):
        v=self.new()
        self.open(v,"queen_house")
        v.turn("So you took her house away.")
        v.turn("I see what you mean.")
        _,t=v.turn("She should have a choice.")
        self.assertEqual(t.get("bridge_to"),"independence")
    def test_old_context_is_not_reused(self):
        v=self.new()
        self.open(v,"queen_house")
        v.turn("Do you like trains?")
        _,t=v.turn("She should have a choice.")
        self.assertNotIn("bridge_id",t)
    def test_guarded_transition_requires_both_conditions(self):
        for trust,elaborated in ((0,False),(4,False),(0,True)):
            v=self.new()
            self.open(v,"affection_reflection")
            v.trust=trust
            if elaborated:
                v.turn("Have you ever found that difficult?")
            r,t=v.turn("Are you thinking of Theodor?")
            self.assertEqual(t.get("graph_act"),"bridge_guarded")
            self.assertEqual(t["retrieved"],[])
            self.assertNotIn("Theodor",r)
    def test_quote_does_not_transition(self):
        v=self.new()
        self.open(v,"queen_house")
        _,t=v.turn('He said, "She should have a choice."')
        self.assertNotIn("bridge_id",t)
    def test_no_unrelated_bridge(self):
        v=self.new()
        self.open(v,"clock_reliability")
        _,t=v.turn("She should have a choice.")
        self.assertNotIn("bridge_id",t)
    def test_each_association_after_completion(self):
        for row in ASSOCIATIVE:
            with self.subTest(source=row["from"]):
                v=self.new()
                self.open(v,row["from"])
                # Every scene has a literal or regex root repair cue. Use the
                # first literal alternative, then acknowledge that repair.
                cue=GRAPHS[row["from"]]["nodes"]["root"][0]["cue"]
                if cue.startswith("(?:"):
                    cue=cue[3:-1].split("|")[0]
                _,t=v.turn(cue+".")
                self.assertEqual(t.get("graph_act"),"misunderstand")
                _,t=v.turn("I see what you mean.")
                self.assertEqual(t.get("graph_node"),"closed")
                r,t=v.turn("Interesting.")
                self.assertEqual(t.get("bridge_id"),row["id"])
                self.assertEqual(t.get("bridge_kind"),"associative")
                self.assertEqual(v.graphs.active,(row["to"],"root"))
                self.assertEqual(t["calls"],0)
    def test_no_association_before_completion(self):
        v=self.new()
        self.open(v,"queen_house")
        _,t=v.turn("Interesting.")
        self.assertNotEqual(t.get("bridge_kind"),"associative")
    def test_private_topic_not_associatively_reopened(self):
        v=self.new()
        self.open(v,"theodor_choice")
        v.turn("You never cared for him.")
        v.turn("I see what you mean.")
        _,t=v.turn("Interesting.")
        self.assertNotEqual(t.get("bridge_kind"),"associative")
    def test_three_new_graphs_have_local_paths(self):
        for source,q,reply in (("independence","Have you ever been too controlling?","Thank you for telling me."),
                               ("vanity_reflection","Do you need other people to admire you?","I see."),
                               ("affection_reflection","Have you ever found that difficult?","Tell me more.")):
            v=self.new()
            self.open(v,source)
            _,t=v.turn(q)
            self.assertEqual(t.get("graph_act"),"revelation")
            _,t=v.turn(reply)
            self.assertEqual(t.get("graph_node"),"closed")
if __name__=="__main__":
    unittest.main()
