"""Native delivered dialogue, not a simulated or human-rated output."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import BANK, BRIDGES, REJOINDERS, named_opinion_release
from pach_public_thread import propose
from dialogue_acts import detect

KEY="repaired clock"
TARGET=BRIDGES[KEY]
CHALLENGE=REJOINDERS[KEY,"challenge"]
BRIDGE=BANK[TARGET].speech

class ClockDialogueTests(unittest.TestCase):
    def turn(self,v,raw):
        count=len(v.history)
        r,t=v.turn(raw)
        self.assertEqual(len(v.history),count+1)
        self.assertEqual(v.history[-1],(raw,r))
        self.assertEqual(t['calls'],0)
        return r,t

    def seed(self,who="Guest"):
        v=RecollectionVisit(Individual(),who)
        self.assertEqual(self.turn(v,"Can we discuss repaired clocks?")[0],BANK[KEY].speech)
        self.assertEqual(self.turn(v,"Do go on.")[0],REJOINDERS[KEY,"why"])
        return v

    def test_actual_disagreement_elaboration_release(self):
        v=self.seed()
        self.assertEqual(self.turn(v,"I am not persuaded.")[0],CHALLENGE)
        self.assertEqual(self.turn(v,"Tell me more.")[0],BRIDGE)
        self.assertEqual(self.turn(v,"Actually, let us leave clocks alone.")[1]['route'],"opinion500_release")
        self.assertIsNone(v.public_thread)
        self.assertIsNone(v.bank_topic)
        self.assertNotEqual(self.turn(v,"Tell me more.")[0],BRIDGE)

    def test_holdouts_composed_act_and_modal_elaboration(self):
        for challenge,elaboration in (
            ("Honestly, your argument has not quite persuaded me.","Could you say a little more?"),
            ("I remain unconvinced.","Would you tell me a bit more about that?"),
            ("I still disagree.","Can you tell me something more?"),
        ):
            with self.subTest(challenge=challenge,elaboration=elaboration):
                v=self.seed()
                self.assertEqual(detect(challenge),"disagree")
                self.assertEqual(self.turn(v,challenge)[0],CHALLENGE)
                self.assertEqual(detect(elaboration),"continue")
                self.assertEqual(self.turn(v,elaboration)[0],BRIDGE)
                self.assertEqual(self.turn(v,"Well, let us leave clocks alone.")[1]['route'],"opinion500_release")
                self.assertIsNone(v.public_thread)

    def test_named_release_current_and_adjacent_bridge_only(self):
        v=self.seed()
        self.assertEqual(self.turn(v,"Actually, let us leave a repaired clock alone.")[1]['route'],"opinion500_release")
        v=RecollectionVisit(Individual(),"Guest")
        self.turn(v,"What do you think of a demonstration without records?")
        self.assertFalse(named_opinion_release("Actually, let us leave clocks alone.",v.bank_topic,v.history))
        self.assertNotEqual(self.turn(v,"Actually, let us leave clocks alone.")[1]['route'],"opinion500_release")

    def test_controls(self):
        for raw in ('He said, "I am not persuaded."', "I am not unpersuaded.",
                    "I am not persuaded. Where is Paris?",
                    'He said, "Actually, let us leave clocks alone."',
                    "Actually, let us leave Henry alone.",
                    "Actually, let us leave clocks alone. Where is Paris?",
                    "Could you say a little more about mercury?",
                    "Could you say a little more? Where is Paris?"):
            with self.subTest(raw=raw):
                v=self.seed();r,t=self.turn(v,raw)
                self.assertNotIn(r,(CHALLENGE,BRIDGE))
                self.assertNotEqual(t.get("route"),"opinion500_release")
        v=self.seed()
        self.turn(v,"I am not persuaded.")
        self.assertNotEqual(self.turn(v,"I am not persuaded.")[0],CHALLENGE)

    def test_stale_history_and_other_visitor(self):
        v=self.seed()
        other=RecollectionVisit(v.individual,"Elizabeth")
        self.assertNotEqual(self.turn(other,"I am not persuaded.")[0],CHALLENGE)
        self.turn(v,"Do you have a favourite author?")
        self.assertNotEqual(self.turn(v,"I am not persuaded.")[0],CHALLENGE)
        v=self.seed()
        self.assertIsNone(propose("I am not persuaded.","Substituted output",v.public_thread,set(),general_acts=True))
        self.assertIsNone(detect("Could you say a little more about mercury?"))
if __name__=="__main__": unittest.main()
