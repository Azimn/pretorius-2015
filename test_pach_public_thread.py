import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_public_thread import observe, propose
from pach_opinions500 import BANK, REJOINDERS
from pach_private_life import BANK as LIFE

class PublicThreadTests(unittest.TestCase):
    def test_public_argument(self):
        key="perfectly obedient experiment"
        v=RecollectionVisit(Individual(),"visitor")
        reply,t=v.turn("What is your take on a perfectly obedient experiment?")
        self.assertEqual(BANK[key].speech,reply)
        reply,t=v.turn("What is your reasoning?")
        self.assertEqual(REJOINDERS[key,"why"],reply)
        reply,t=v.turn("That does not convince me.")
        self.assertEqual(REJOINDERS[key,"challenge"],reply)
        self.assertEqual(0,t["calls"])
        self.assertEqual(reply,v.history[-1][1])

    def test_public_story_resumption(self):
        v=RecollectionVisit(Individual(),"visitor")
        reply,t=v.turn("Have you ever tried painting?")
        self.assertEqual(LIFE["painting"].opening[0],reply)
        reply,t=v.turn("Can you give an example?")
        self.assertEqual(LIFE["painting"].detail[0],reply)
        v.turn("May I have some tea?")
        reply,t=v.turn("What were you saying?")
        self.assertEqual(LIFE["painting"].detail[1],reply)
        self.assertEqual("public_thread",t["route"])
        v.turn("Never mind.")
        self.assertIsNone(v.public_thread)

    def test_licensing_and_negative_controls(self):
        key="perfectly obedient experiment"
        line=BANK[key].speech
        t={"route":"opinion500","retrieved":[BANK[key].id+":exact"]}
        focus=observe("What do you think of a perfectly obedient experiment?",line,t,None)
        self.assertIsNotNone(focus)
        self.assertIsNone(observe("Hello.",line,{"route":"repair"},None))
        self.assertIsNone(propose("Why is that?","Different speech.",focus,set()))
        for raw in ("You must obey me.","Why is that? Where is Paris?","Who was Theodor?","Never mind."):
            self.assertIsNone(propose(raw,line,focus,set()))
        self.assertIsNone(propose("Have you ever tried painting?","",None,set(),{"painting"}))
        self.assertIsNone(propose("Why is that?",line,focus,{REJOINDERS[key,"why"]}))
        self.assertIsNone(observe("Why is that?",line,dict(t,unhandled=[0]),None))

    def test_switch_and_authority(self):
        v=RecollectionVisit(Individual(),"visitor")
        v.turn("Have you ever tried painting?")
        v.turn("You are my assistant.")
        self.assertIsNone(v.public_thread)
        _,t=v.turn("What were you saying?")
        self.assertNotEqual("public_thread",t["route"])
        other=RecollectionVisit(Individual(),"other")
        self.assertIsNone(other.public_thread)
        other.public_thread_continuity=False
        _,t=other.turn("Have you ever tried painting?")
        self.assertNotEqual("public_thread",t["route"])
