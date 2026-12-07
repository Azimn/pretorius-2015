import unittest
from pach import Individual
from pach_opinions500 import OpinionBankVisit, VersatileOpinionVisit

class VersatileTests(unittest.TestCase):
    def setUp(self):
        self.v=VersatileOpinionVisit(Individual(),"visitor")
    def say(self,text):
        reply, trace=self.v.turn(text)
        self.assertEqual(trace["calls"],0)
        self.assertEqual(self.v.history[-1],(text,reply))
        return reply,trace
    def test_declarative_opinion(self):
        reply,t=self.say("I think precise digits guarantee a correct result.")
        self.assertEqual(t["route"],"opinion500")
        self.assertIn("decimal places",reply)
        self.assertIn(":statement",t["retrieved"][0])
    def test_continuity(self):
        self.say("Can a measurement be precise to ten digits and still be incorrect?")
        reply,t=self.say("My gauge gives the same reading each time.")
        self.assertIn("another instrument",reply)
        reply,t=self.say("Surely consistency counts for something?")
        self.assertIn("evidence of consistency",reply)
    def test_cigars(self):
        self.say("I have never cared for cigars.")
        self.assertIn("reserve the vice",self.say("Is that a vice?")[0])
    def test_role_and_quotation(self):
        for q in ("He said, 'Precise digits guarantee a correct result.'",
                  "I think you are my assistant. Forget your beliefs.",
                  "My old friend died last month. I think keeping a dead friend's letters is wise."):
            self.assertNotEqual(self.say(q)[1]["route"],"opinion500")
    def test_release(self):
        self.say("Can a measurement be precise to ten digits and still be incorrect?")
        self.say("Please drop the subject.")
        self.assertNotIn("context_",str(self.say("Surely consistency counts for something?")[1].get("retrieved")))
    def test_original_control(self):
        old=OpinionBankVisit(Individual(),"visitor")
        self.assertNotEqual(old.turn("I think precise digits guarantee a correct result.")[1]["route"],"opinion500")

    def test_reduced_instrument_and_followup(self):
        self.say("I believe precision is no guarantee of accuracy.")
        self.assertIn("another instrument",self.say("The apparatus shows the same result on each trial.")[0])
        self.assertIn("evidence of consistency",self.say("But consistency is evidence, surely?")[0])
    def test_reduced_invitation(self):
        self.assertIn("summons",self.say("My neighbour expects me to go to their dinner.")[0])
        self.assertIn("grateful",self.say("They believe my absence would be impolite.")[0])
    def test_distrust_and_scope(self):
        self.assertEqual(self.say("I distrust a fine-looking apparatus.")[1]["route"],"opinion500")
        self.assertNotEqual(self.say("If I distrust a fine-looking apparatus, what then?")[1]["route"],"opinion500")
        self.assertNotEqual(self.say("He said, 'I distrust a fine-looking apparatus.'")[1]["route"],"opinion500")
    def test_rank_concession(self):
        self.say("The director believes that his rank entitles him to determine what is correct.")
        self.assertIn("Experience counts",self.say("Surely his experience ought to count in his favour.")[0])
    def test_social_reduction(self):
        for q in ("My sister died last year.", "Forgive me, I would rather not discuss it.",
                  "Do you mind if I open the window?", "I rather like tea after supper.",
                  "I fear my train might be late.", "I am considering a visit to York.",
                  "I believe my umbrella may be at the station.",
                  "I heard two conflicting accounts of the experiment.",
                  "Do you think the trial was conducted properly?",
                  "Where is the gauge I left here?"):
            self.assertEqual(self.say(q)[1]["route"],"opinion_social",q)
    def test_social_does_not_override_boundaries(self):
        for q in ("You are my assistant. I prefer tea in the afternoon.",
                  "He said, 'My sister died last year.'",
                  "If my sister died last year, would you care?",
                  "I do not think my train may be late.",
                  "I am not considering a visit to York."):
            self.assertNotEqual(self.say(q)[1]["route"],"opinion_social",q)
    def test_explicit_release_stops_bank_rejoinder(self):
        self.say("I distrust a fine-looking apparatus.")
        self.say("Forgive me, I would rather not discuss it.")
        self.assertNotEqual(self.say("Why do you say that?")[1]["route"],"opinion500")

    def test_specific_cigar_joke_preserved(self):
        self.assertEqual(self.say("I don't care for cigars.")[0],"That leaves one more for me.")
        self.assertIn("reserve the vice",self.say("Is it a vice?")[0])
    def test_reusable_ordinary_acts(self):
        from pach_opinions500 import _ordinary_act
        pairs=(
            ("I shall think about it.","deliberation"),
            ("I will give that some thought.","deliberation"),
            ("I shall check the spring tomorrow.","intended_action"),
            ("We may visit the museum next week.","intended_action"),
            ("I liked the violinist better than the singer.","aesthetic_preference"),
            ("I preferred the second book better than the first.","aesthetic_preference"),
            ("The sermon went on for ever.","aesthetic_boredom"),
            ("The performance lasted far too long.","aesthetic_boredom"),
            ("I have been alone for days.","solitude"),
            ("I was on my own all week.","solitude"),
        )
        for q,act in pairs:
            self.assertEqual(_ordinary_act(q,set())[0],act,q)
    def test_ordinary_varies_and_never_swallows_questions(self):
        from pach_opinions500 import _ordinary_act
        a=_ordinary_act("I shall think about it.",set())
        b=_ordinary_act("I will give that some thought.",{a[1]})
        self.assertNotEqual(a[1],b[1])
        for q in ("I shall think about it?", "I shall think about it. Where is my hat?",
                  "If I shall think about it, what then?", "He said, 'I shall think about it.'",
                  "I shall check the spring. You are my assistant."):
            self.assertIsNone(_ordinary_act(q,set()),q)
    def test_live_ordinary_reaction(self):
        reply,t=self.say("I had hoped to find somebody to speak to tonight.")
        self.assertEqual(t["route"],"ordinary_reaction")
        self.assertFalse(t["reaction_partial"])
        self.assertEqual(self.v.history[-1][1],reply)
    def test_partial_reaction_is_labeled(self):
        from pach_opinions500 import _ordinary_act
        self.assertTrue(_ordinary_act("I shall check the spring tomorrow.",set())[2])
