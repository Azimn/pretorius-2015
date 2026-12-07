import unittest
from pach import Individual
from pach_reference import BANK,ReferenceVisit

class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.v=ReferenceVisit(Individual(),"v")
    def turn(self,text):
        r,t=self.v.turn(text)
        self.assertEqual(self.v.history[-1],(text,r))
        self.assertEqual(t["calls"],0)
        self.assertEqual(self.v.individual.visitor_reports,{})
        return r,t
    def test_direct_answer_factual_and_grounded(self):
        r,t=self.turn("How does a needle telegraph work?")
        self.assertIn("current",r)
        self.assertIn("magnetic needle",r)
        self.assertNotIn("?",r)
        self.assertEqual(t["sources"],[BANK["telegraph"].source])
        self.assertEqual(t["authored_fields"],["fact"])
    def test_judgment_has_separate_provenance(self):
        r,t=self.turn("Do you like magic lanterns?")
        self.assertIn("I like",r)
        self.assertEqual(t["authored_fields"],["opinion"])
        self.assertNotIn("biography",t["retrieved"])
    def test_quotes_hypotheticals_and_unknown_asks_abstain(self):
        for q in ('My pupil asked, "How does a pendulum work?"',
                  "If I ask how does a pendulum work, who will answer?",
                  "What caused the stain on my sheet?"):
            with self.subTest(q=q):
                self.assertNotEqual(self.turn(q)[1]["route"],"reference")
    def test_close_blocks_elliptical_followup_but_not_new_question(self):
        self.turn("What is a stereoscope?")
        self.assertEqual(self.turn("Never mind. How does a magic lantern work?")[1]["retrieved"][0],"lantern:fact")
        self.assertNotEqual(self.turn("Why is that?")[1]["route"],"reference")
    def test_direct_questions_compose_with_practical_reply(self):
        r,t=self.turn("May I put my case down? How does a magic lantern work?")
        self.assertIn("By all means",r)
        self.assertIn("lens",r)
        self.assertEqual(t["unhandled"],[])
    def test_does_not_treat_question_as_pause(self):
        self.turn("What is a stereoscope? Where is my grandmother's old stereoscope?")
        self.assertIsNone(self.v.on_conversation_pause())
    def test_actual_host_pause_once_then_receives_go_on(self):
        self.assertIsNone(self.v.on_conversation_pause())
        self.turn("Good evening.")
        n=len(self.v.history)
        r,t=self.v.on_conversation_pause()
        self.assertEqual(len(self.v.history),n)
        self.assertEqual(t["route"],"reference_idle")
        self.assertIsNone(self.v.on_conversation_pause())
        self.assertIn("Light passes",self.turn("Go on.")[0])
        self.turn("Good night.")
        self.assertIsNone(self.v.on_conversation_pause())
    def test_decline_protects_fixation(self):
        _,a=self.turn("Choose a subject.")
        self.assertEqual(a["retrieved"],["lantern:invite"])
        self.assertEqual(self.turn("No, thank you.")[1]["route"],"reference_topic_declined")
        self.assertIsNone(self.v.on_conversation_pause())
        _,b=self.turn("You choose a subject.")
        self.assertNotEqual(a["retrieved"],b["retrieved"])
    def test_unknown_specific_not_invented(self):
        r,t=self.turn("When was the magic lantern invented?")
        self.assertEqual(r,"The date escapes me.")
        self.assertEqual(t["authored_fields"],["boundary"])

    def test_compound_invitation_not_allowed_to_hide_unknown_question(self):
        r,t=self.turn("Very well. You choose a subject.")
        self.assertIn("invite",t["retrieved"][0])
        r,t=self.turn("Choose a subject. What did my father think of you?")
        self.assertNotEqual(t["route"],"reference")

    def test_asks_for_taste_not_how_it_works(self):
        self.turn("How does a magic lantern work?")
        r,t=self.turn("I'd rather hear what you like about it, not how it works.")
        self.assertIn("I like",r)
        self.assertEqual(t["authored_fields"],["opinion"])
