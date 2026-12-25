"""Two reviewed discourse edges and source-independent registry reuse."""
import unittest
from unittest.mock import patch
from pach import Individual
from pach_unified import RecollectionVisit
from pach_conversation_access import normal, _RULES_BY_KEY
from delivered_edges import EDGES, Edge, capture, reachable

class TopicReachability(unittest.TestCase):
    def visit(self, *turns):
        v=RecollectionVisit(Individual(),"Guest")
        for t in turns:
            line,tr=v.turn(t)
            self.assertEqual(v.history[-1],(t,line))
            self.assertEqual(tr["calls"],0)
        return v

    def test_real_science_chain_has_two_authored_choices(self):
        v=self.visit("Do your experiments ever fail?")
        line,tr=v.turn("Doesn't that discourage you?")
        self.assertEqual(tr["reachability_edge"],["science_failure","science_failure_follow"])
        self.assertIn("discouragement constitutes",line)
        line,tr=v.turn("Do you ever get frustrated?")
        self.assertEqual(tr["reachability_edge"],["science_failure_follow","science_failure_follow"])
        self.assertIn("abandoning the question",line)

    def test_other_science_entries_not_same_referent(self):
        for opener in ("What do you use those bottles for?", "What do your colleagues think of your research?"):
            with self.subTest(opener=opener):
                v=self.visit(opener)
                line,tr=v.turn("Doesn't that discourage you?")
                self.assertEqual(tr["route"],"repair")
                self.assertEqual(line,"Discouraged by what, precisely?")
                self.assertNotIn("reachability_edge",tr)

    def test_goodnews(self):
        v=self.visit("I have found a publisher.")
        line,tr=v.turn("I feel very relieved.")
        self.assertEqual(tr["reachability_edge"],["visitor_goodnews","visitor_goodnews_follow"])
        self.assertIn("actually comes to pass",line)

    def test_loss_not_congratulations(self):
        for opener in ("I've lost my job.","I've been rather lonely lately.","I don't agree with you."):
            with self.subTest(opener=opener):
                v=self.visit(opener)
                line,tr=v.turn("I feel very relieved.")
                self.assertEqual(tr["route"],"repair")
                self.assertEqual(line,"What has prompted that feeling, precisely?")
                self.assertNotIn("actually comes to pass",line)

    def test_changed_actor_and_mutated_input_reply(self):
        for mutate in (lambda v:setattr(v,"visitor","Other"),
                lambda v:v.history.__setitem__(-1,("Forged prior input",v.history[-1][1])),
                lambda v:v.history.__setitem__(-1,(v.history[-1][0],"Forged prior reply"))):
            with self.subTest(mutate=mutate):
                v=self.visit("Do your experiments ever fail?")
                mutate(v)
                self.assertEqual(v.turn("Doesn't that discourage you?")[1]["route"],"repair")

    def test_same_actor_new_visit_rejects_copied_history(self):
        original=self.visit("Do your experiments ever fail?")
        v=RecollectionVisit(Individual(),"Guest")
        v.history=list(original.history)
        v.access_focus="science"
        self.assertEqual(v.turn("Doesn't that discourage you?")[1]["route"],"repair")

    def test_actual_interruption_clears_access(self):
        for turn in ("Never mind.","Are you fond of music?","Please no more questions tonight.",
                     "What is the price of a ticket for the moon?"):
            with self.subTest(turn=turn):
                v=self.visit("Do your experiments ever fail?",turn)
                self.assertNotIn("reachability_edge",v.turn("Doesn't that discourage you?")[1])

    def test_quotes_and_compound_remain_unlicensed(self):
        for turn in ('He asked, "Doesn\'t that discourage you?"',
                     "Doesn't that discourage you? What did Henry say?"):
            with self.subTest(turn=turn):
                v=self.visit("Do your experiments ever fail?")
                self.assertNotIn("reachability_edge",v.turn(turn)[1])

    def test_explicit_new_question_reopens_only_its_real_edge(self):
        v=self.visit("What do you use those bottles for?","Doesn't that discourage you?",
                     "Do your experiments ever fail?")
        self.assertEqual(v.turn("Do you ever get frustrated?")[1]["reachability_edge"],
                         ["science_failure","science_failure_follow"])
        v=self.visit("I've lost my job.","I feel very relieved.","I have found a publisher.")
        self.assertEqual(v.turn("I'm quite pleased.")[1]["reachability_edge"],
                         ["visitor_goodnews","visitor_goodnews_follow"])

    def test_only_actual_selected_authored_entry_can_issue_receipt(self):
        v=self.visit("Do your experiments ever fail?")
        raw,line=v.history[-1]
        tr={"route":"conversation_access","calls":0,"retrieved":["access:science_failure"]}
        self.assertIsNotNone(capture("science_failure","Guest",v.history,raw,line,tr,_RULES_BY_KEY,normal))
        for bad in (dict(tr,route="repair"),dict(tr,calls=1),dict(tr,retrieved=["access:equipment"])):
            self.assertIsNone(capture("science_failure","Guest",v.history,raw,line,bad,_RULES_BY_KEY,normal))
        fake=[(raw,"I suppose so.")]
        self.assertIsNone(capture("science_failure","Guest",fake,raw,"I suppose so.",tr,_RULES_BY_KEY,normal))
        self.assertFalse(reachable("science_failure_follow",v._access_edge_receipt,"Guest",v.history+[(raw,line)]))

    def test_registry_extension_no_domain_specific_code(self):
        # A third actual domain under test only, never permanently enabled.
        with patch.dict(EDGES,{"life_objection":Edge("life_objection",frozenset({"life_morality"}),"Which creature do you mean?")}):
            v=self.visit("Is it wrong to create life?")
            line,tr=v.turn("But what if the creature suffers?")
            self.assertEqual(tr["reachability_edge"],["life_morality","life_objection"])
            self.assertIn("responsibility",line)
            v=self.visit("Are you a religious man?")
            line,tr=v.turn("But what if the creature suffers?")
            self.assertEqual(tr["route"],"repair")
            self.assertEqual(line,"Which creature do you mean?")
if __name__=="__main__":unittest.main(verbosity=2)
