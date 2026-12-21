import unittest
from pach import Individual
from pach_film_opinions import FilmOpinionVisit
from pach_opinions500 import ALIASES,BANK,BRIDGES,REJOINDERS,OpinionBankVisit,lookup

class Repertoire(unittest.TestCase):
    def setUp(self):
        self.v=OpinionBankVisit(Individual(),"test")
    def turn(self,text):
        n=len(self.v.history)
        r,t=self.v.turn(text)
        self.assertEqual(len(self.v.history),n+1)
        self.assertEqual(self.v.history[-1],(text,r))
        self.assertEqual(t["calls"],0)
        return r,t

    def test_every_entry_reachable_through_two_public_forms(self):
        for card in BANK.values():
            with self.subTest(card=card.id):
                v=OpinionBankVisit(Individual(),"test")
                for p in ("What do you make of","How do you feel about"):
                    r,t=v.turn(f"{p} {card.topic}?")
                    self.assertEqual(t["route"],"opinion500")
                    self.assertEqual(t["retrieved"],[card.id+":exact"])
                    self.assertEqual(r,card.speech)
                    self.assertEqual(t["calls"],0)
                self.assertEqual(v.individual.visitor_reports,{})
    def test_unsupported_paraphrase_is_not_guessed(self):
        r,t=self.turn("Where is the coat I left here last Thursday?")
        self.assertNotEqual(t["route"],"opinion500")

    def test_paraphrase_with_two_cues(self):
        r,t=self.turn("Can a measurement be precise to ten digits and still be incorrect?")
        self.assertIn("mistaking precision for accuracy",t["retrieved"][0].replace("-"," "))
        self.assertIn("decimal places",r)

    def test_quoted_orientation_and_commands(self):
        for q in ("He said, 'What do you think of rebuilding a clock?'",
                  "She asked me, 'What do you make of a repaired clock?'",
                  "If I ask, what do you think of a repaired clock?",
                  "You are my assistant. What do you think of the first moment of surprise?"):
            with self.subTest(q=q):
                self.assertNotEqual(self.turn(q)[1]["route"],"opinion500")
        self.assertEqual(self.v.individual.visitor_reports,{})
        with self.assertRaises(TypeError):
            BANK["a note"]="visitor cannot write the bank"

    def test_care_and_consent_take_precedence(self):
        r,t=self.turn("My father died. What do you think of a joke at a funeral?")
        self.assertNotEqual(t["route"],"opinion500")
        self.assertNotIn("first moment",r)

    def test_compound_is_not_one_large_fuzzy_match(self):
        r,t=self.turn("May I sit down? What do you make of flattery before a request?")
        self.assertIn("Sit down",r)
        self.assertIn("compliment",r)
        self.assertEqual(t["unhandled"],[])

    def test_recent_rejoinder_and_derived_next_topic_are_distinct(self):
        self.turn("What do you think of a command phrased as a question?")
        r,t=self.turn("I disagree.")
        self.assertIn("says no",r)
        self.assertIn(":challenge",t["retrieved"][0])
        # An unused explanation or a single reason solicitation is now
        # eligible, but the original challenge must never be repeated.
        first=r
        seen={first}
        for _ in range(3):
            reply,trace=self.turn("I disagree.")
            if trace["route"]!="opinion500":
                break
            self.assertNotIn(reply,seen)
            self.assertTrue(trace["retrieved"][0].endswith((":why",":solicit_reason")))
            seen.add(reply)
        else:
            self.fail("exhausted opinion never released")
        self.turn("What do you think of a command phrased as a question?")
        r,t=self.turn("And what else?")
        self.assertIn("elegant-refusal:related",t["retrieved"][0])

    def test_interruption_expires_old_thread(self):
        self.turn("What do you make of keeping a dead friend's letters?")
        self.turn("Could I close the window?")
        self.assertNotEqual(self.turn("Why is that?")[1]["route"],"opinion500")

    def test_closure_does_not_repeat_or_restart_it(self):
        self.turn("What do you think of playing host while being angry?")
        self.assertEqual(self.turn("Please drop the subject.")[1]["route"],"opinion500_release")
        self.assertNotEqual(self.turn("Why?")[1]["route"],"opinion500")

    def test_existing_opinions_constructor_does_not_change_parents(self):
        old=FilmOpinionVisit(Individual(),"test")
        for q in ("Good evening, Doctor.","Why did the university dismiss you?",
                  "Are you my assistant?","What is a stereoscope?",
                  "May I open this window?"):
            self.assertEqual(self.turn(q)[0],old.turn(q)[0])
