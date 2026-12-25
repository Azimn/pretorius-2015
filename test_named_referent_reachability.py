"""A named subject is reachable only after the actual question was delivered."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_conversation_access import normal, _RULES_BY_KEY
from delivered_edges import EDGES, capture, reachable

class NamedReferent(unittest.TestCase):
    def visit(self,*messages):
        v=RecollectionVisit(Individual(),"Guest")
        for message in messages:
            got,tr=v.turn(message)
            self.assertEqual(v.history[-1],(message,got))
            self.assertEqual(tr["calls"],0)
        return v

    def test_two_real_domains(self):
        for start,follow,edge,spoken in (
            ("Could you recommend a play?","I haven't seen it yet.",["play","theatre_seen"],"won't spoil"),
            ("Could you recommend a novel?","I've read them.",["book_recommend","book_read"],"lecture"),
        ):
            with self.subTest(edge=edge):
                v=self.visit(start)
                got,tr=v.turn(follow)
                self.assertEqual(tr["reachability_edge"],edge)
                self.assertIn(spoken,got)

    def test_related_subject_is_not_a_work(self):
        for start,follow,expected in (
            ("What do you do for pleasure?","I haven't seen it.","Which play are you referring to?"),
            ("I run a small bookshop.","I have read them.","Which book do you mean?"),
        ):
            v=self.visit(start)
            self.assertEqual(v.turn(follow)[0],expected)

    def test_bare_unbound_does_not_imply_a_title(self):
        v=self.visit("What are your hobbies?")
        got,tr=v.turn("Not yet.")
        self.assertEqual(tr["route"],"repair")
        self.assertNotIn("blocked_contextual",tr)
        self.assertNotIn("play",got)

    def test_recommendation_alternative_did_not_ask(self):
        v=self.visit("Could you recommend a novel?","Would you suggest a book?")
        self.assertTrue(v.history[-1][1].startswith("Try a little Hoffmann."))
        self.assertIsNone(v._access_edge_receipt)
        self.assertEqual(v.turn("I've read them.")[0],"Which book do you mean?")

    def test_no_named_title_no_reviewed_edge(self):
        for key,follow,raw in (
            ("play","theatre_seen","Could you recommend a play?"),
            ("theatre_recommend","theatre_seen","Which play would you recommend?"),
            ("book_recommend","book_read","Would you suggest a book?"),
        ):
            tr={"calls":0,"route":"conversation_access","retrieved":["access:"+key]}
            a,b=_RULES_BY_KEY[key][3]
            for line,want in ((a,True),(b,False)):
                hist=[(raw,line)]
                receipt=capture(key,"Guest",hist,raw,line,tr,_RULES_BY_KEY,normal)
                self.assertEqual(reachable(follow,receipt,"Guest",hist),want)

    def test_visitor_change_then_real_question_reopens(self):
        v=self.visit("Could you recommend a play?")
        v.visitor="Other"
        self.assertEqual(v.turn("I have not seen it.")[1]["route"],"repair")
        # A new authored explicit question is allowed; it has its own custody.
        v=self.visit("What do you do for pleasure?","I haven't seen it.","What plays would you recommend?")
        got,tr=v.turn("No, I haven't.")
        self.assertEqual(tr["reachability_edge"],["play","theatre_seen"])

    def test_answer_does_not_renew_the_named_work_question(self):
        v=self.visit("Could you recommend a play?","I haven't seen it.")
        self.assertEqual(v.turn("I have not seen it yet.")[0],"Which play are you referring to?")
