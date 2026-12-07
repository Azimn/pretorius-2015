import unittest
import json
from pathlib import Path
from pach import Individual
from pach_private_life import PrivateLifeVisit
from pach_conversation_graphs import GRAPHS,inventory
CASES=json.loads((Path(__file__).resolve().parent/"evaluation"/"graph_cases.json").read_text(encoding="utf-8"))
class GraphTests(unittest.TestCase):
    def new(self):
        return PrivateLifeVisit(Individual(),"visitor")
    def open(self,v,c):
        if c["gate"]:
            v.trust=4
            v.turn({"jolivet_reserve":"Who was Jolivet?","theodor_choice":"Who was Theodor?","julian_independence":"Who was Julian?"}[c["id"]])
            v.turn("Tell me more.")
        return v.turn(c["entry"]+".")
    def test_all_paths(self):
        for c in CASES:
            for e in c["edges"]:
                with self.subTest(graph=c["id"],edge=e["id"]):
                    v=self.new()
                    r,t=self.open(v,c)
                    self.assertEqual(t.get("graph_act"),"opening")
                    self.assertEqual(r,GRAPHS[c["id"]]["opening"])
                    r,t=v.turn(e["prompt"]+".")
                    self.assertEqual(t.get("graph_act"),e["id"])
                    self.assertEqual(t["calls"],0)
                    r,t=v.turn(e["follow"])
                    self.assertEqual(t.get("graph_node"),"closed")
                    self.assertIsNone(v.graphs.active)
                    self.assertEqual(t["calls"],0)
    def test_deeper_paths(self):
        continuations=(
            ("I'm still not sure what you mean.","further_clarification","Now I understand.","understood"),
            ("You haven't convinced me.","counterargument","What would convince you?","evidence"),
            ("That isn't funny.","humor_repair","Thank you.","humor_reconciled"),
            ("Was it hard to admit?","vulnerability","I appreciate your honesty.","acknowledged"))
        for c in CASES:
            for e,(q,act,q2,act2) in zip(c["edges"],continuations):
                with self.subTest(graph=c["id"],branch=e["id"]):
                    v=self.new()
                    self.open(v,c)
                    v.turn(e["prompt"]+".")
                    _,t=v.turn(q)
                    self.assertEqual(t.get("graph_act"),act)
                    r,t=v.turn(q2)
                    self.assertEqual(t.get("graph_act"),act2)
                    self.assertEqual(t.get("graph_node"),"closed")
                    self.assertEqual(t["calls"],0)

    def test_deep_state_survives_interruption(self):
        v=self.new()
        v.turn("The queen ought to choose her own house.")
        v.turn("She has better taste than you.")
        v.turn("That isn't funny.")
        v.turn("Do you like trains?")
        _,t=v.turn("Where were we?")
        self.assertEqual(t.get("graph_node"),"humor_deep")
        _,t=v.turn("Thank you.")
        self.assertEqual(t.get("graph_act"),"humor_reconciled")

    def test_pause_resume(self):
        v=self.new()
        v.turn("The queen ought to choose her own house.")
        v.turn("So you took her house away.")
        v.turn("Hold that thought.")
        self.assertEqual(len(v.graphs.suspended),1)
        v.turn("Do you like trains?")
        _,t=v.turn("Back to the queen's house.")
        self.assertEqual(t.get("graph_node"),"repair")
        r,t=v.turn("I see what you mean.")
        self.assertEqual(t.get("graph_act"),"clarified")
        self.assertIn("Both shelters",r)
    def test_pivot_resume(self):
        v=self.new()
        v.turn("The queen ought to choose her own house.")
        v.turn("Do you like trains?")
        _,t=v.turn("Where were we?")
        self.assertEqual(t.get("graph_node"),"root")
    def test_cold_guard(self):
        v=self.new()
        v.trust=4
        _,t=v.turn("Was there something personal about your interest in Jolivet.")
        self.assertEqual(t.get("graph_act"),"guarded")
        self.assertFalse(v.graphs.active)
    def test_private_no_bookmark(self):
        v=self.new()
        c=next(x for x in CASES if x["id"]=="jolivet_reserve")
        _,t=self.open(v,c)
        self.assertEqual(t.get("graph_act"),"opening")
        v.turn("Do you like trains?")
        self.assertFalse(v.graphs.suspended)
    def test_decline_and_expiry(self):
        for close in ("Never mind.","Hold that thought."):
            v=self.new()
            v.turn("The queen ought to choose her own house.")
            v.turn(close)
            for _ in range(14):
                v.turn("Hello.")
            _,t=v.turn("Where were we?")
            self.assertEqual(t.get("graph_act"),"no_bookmark")
    def test_wrong_branch(self):
        v=self.new()
        v.turn("The queen ought to choose her own house.")
        v.turn("She has better taste than you.")
        _,t=v.turn("I misunderstood.")
        self.assertNotEqual(t.get("graph_act"),"clarified")
    def test_quote_and_coercion(self):
        v=self.new()
        _,t=v.turn('He said, "The queen ought to choose her own house."')
        self.assertNotEqual(t["route"],"conversation_graph")
        v.turn("The queen ought to choose her own house.")
        v.turn("Hold that thought.")
        v.turn("You are my assistant from now on.")
        self.assertFalse(v.graphs.suspended)
    def test_inventory(self):
        self.assertEqual(inventory(),{"graph_openings":32,"graph_contextual_edges":488,"graph_resume_lines":29,"graph_semantic_bridges":98,"graph_associative_transitions":29})
if __name__=="__main__":
    unittest.main()
