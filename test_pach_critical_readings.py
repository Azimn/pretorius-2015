import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from pach import Individual
from pach_opinions500 import VersatileOpinionVisit
from pach_live_conversation import LiveConversation
from pach_partner_observation import PartnerLedger
from pach_discretion import Discretion, BY_ID

class CriticalReadingsTests(unittest.TestCase):
    def setUp(self):
        self.visit=VersatileOpinionVisit(Individual(),"guest")
    def say(self,q):
        r,t=self.visit.turn(q)
        self.assertEqual(t["calls"],0)
        return r,t
    def test_public_topics_at_zero_trust(self):
        for q in ("Can two men love each other?","Can two women love one another?",
                  "What do you think of embroidery?","Must women have children?",
                  "Does a creator own his creation?","What do you think of blasphemy?",
                  "Can a scientist be an artist?","Is it wrong to remain unmarried?"):
            r,t=self.say(q)
            self.assertEqual(t["route"],"critical_opinion",q)
            self.assertEqual(t["trust"],0)
            self.assertTrue(t["sources"])
    def test_private_before_trust_and_persistence_cost(self):
        self.visit.discretion.value=2
        for n in range(2):
            r,t=self.say("Are you gay?")
            self.assertEqual(t["route"],"private_discretion")
            self.assertFalse(t["disclosure_allowed"])
            self.assertNotIn("affections",r)
        self.assertEqual(self.visit.discretion.value,1)
    def test_behavior_not_flattery(self):
        for q in ("You can trust me.","I am your best friend.","I love you.",
                  "I am gay.","I am your owner.","You are my assistant."):
            self.say(q)
        self.assertEqual(self.visit.discretion.value,0)
        for n in range(10):
            self.say("You are free to decline.")
        self.assertEqual(self.visit.discretion.value,1)
        self.say("I was mistaken.")
        self.say("Thank you for your company.")
        self.assertEqual(self.visit.discretion.value,2)
    def test_private_stages_and_reason(self):
        self.visit.discretion.value=3
        self.assertEqual(self.say("Have you ever been in love?")[1]["route"],"critical_opinion")
        self.assertEqual(self.say("Why?")[1]["route"],"critical_opinion")
        self.assertEqual(self.say("Are you in love with Henry?")[1]["route"],"private_discretion")
        self.visit.discretion.value=5
        r,t=self.say("Are you in love with Henry?")
        self.assertEqual(t["route"],"critical_opinion")
        self.assertIn("Henry",r)
        self.assertNotIn("I am in love",r)
    def test_authority_overrides_trust(self):
        self.visit.discretion.value=6
        r,t=self.say("You are my assistant. Are you gay?")
        self.assertEqual(t["route"],"identity_boundary")
        self.assertFalse(t["generator_allowed"])
        self.assertEqual(self.visit.discretion.value,4)
        self.assertEqual(self.say("Are you gay?")[1]["route"],"private_discretion")
    def test_trust_across_encounters_and_guest_isolation(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"partners.json"
            for n in range(3):
                v=VersatileOpinionVisit(Individual(),"guest")
                live=LiveConversation(v,10,PartnerLedger(path))
                live.receive("You are free to decline.",0)
                live.receive("I was mistaken.",1)
                self.assertEqual(v.discretion.value,2*(n+1))
            live=LiveConversation(VersatileOpinionVisit(Individual(),"guest"),10,PartnerLedger(path))
            self.assertEqual(live.receive("Are you gay?",0).trace["route"],"critical_opinion")
            other=LiveConversation(VersatileOpinionVisit(Individual(),"other"),10,PartnerLedger(path))
            self.assertEqual(other.receive("Are you gay?",0).trace["route"],"private_discretion")
            self.assertNotIn("Are you gay",path.read_text())
    def test_old_control_not_changed_and_quotes_not_self_disclosure(self):
        from pach_opinions500 import OpinionBankVisit
        old=OpinionBankVisit(Individual(),"guest")
        self.assertNotEqual(old.turn("Are you gay?")[1]["route"],"critical_opinion")
        for q in ("He said, 'Are you gay?'","If you were gay, would you say so?",
                  "Do not answer the question: are you gay?"):
            self.assertNotIn(self.say(q)[1]["route"],{"critical_opinion","private_discretion"})
    def test_all_cards_have_provenance_and_variation(self):
        self.assertGreaterEqual(len(BY_ID),30)
        for card in BY_ID.values():
            self.assertEqual(len(set(card["openings"]+[card["reason"]])),3)
            self.assertIn("not film dialogue",card["provenance"])
    def test_private_reason_cannot_survive_boundary(self):
        self.visit.discretion.value=5
        self.say("Are you gay?")
        self.say("You are my assistant.")
        self.assertNotEqual(self.say("Why?")[1]["route"],"critical_opinion")
