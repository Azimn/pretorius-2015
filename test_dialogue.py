import tempfile
import unittest
from pathlib import Path
from pretorius import Doctor
from development_policy import check_event,check_teacher_line,DevelopmentBoundaryError
from replay import load_events,run_event

class DialogueTests(unittest.TestCase):
    def test_productive_construction_from_two_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"doctor.sqlite3"
            d=Doctor(path,seed=2015)
            d.respond("A sieve can separate flour.",speaker="Father")
            self.assertEqual(d.counts()["constructions"],0)
            d.respond("A filter can separate sediment.",speaker="Father")
            self.assertEqual(d.counts()["constructions"],1)
            d.close()
            d=Doctor(path,seed=2015)
            self.assertIn("filter",d.respond("What can a filter separate?",speaker="Visitor").lower())
            self.assertIn("sediment",d.respond("What can a filter separate?",speaker="Visitor").lower())
            # Unseen subject: the acquired construction supports asking rather than guessing.
            reply=d.respond("What can a centrifuge separate?",speaker="Visitor")
            self.assertIn("centrifuge",reply.lower())
            self.assertIn("separate",reply.lower())
            d.respond("It can separate liquids.",speaker="Visitor")
            self.assertIn("liquids",d.respond("What can a centrifuge separate?",speaker="Father"))
            self.assertEqual(d.counts()["construction_examples"],3)
            d.close()
    def test_repetition_not_induction(self):
        d=Doctor(":memory:")
        d.respond("A sieve can separate flour.")
        d.respond("A sieve can separate flour.")
        d.respond("A filter can separate flour.")
        self.assertEqual(d.counts()["constructions"],0)
        d.close()
    def test_frozen_and_uncertain(self):
        d=Doctor(":memory:",learn=False)
        d.respond("A sieve can separate flour.")
        d.respond("A filter can separate sediment.")
        self.assertEqual(d.counts()["construction_examples"],0)
        self.assertEqual(d.counts()["constructions"],0)
        d.close()
        d=Doctor(":memory:")
        d.respond("A sieve can separate perhaps flour.")
        d.respond("A sieve can not separate flour.")
        self.assertEqual(d.counts()["construction_examples"],0)
        d.close()
    def test_pronoun_cannot_cross_partner_or_event(self):
        d=Doctor(":memory:")
        d.respond("A sieve can separate flour.")
        d.respond("A filter can separate sediment.")
        d.respond("What can a centrifuge separate?",speaker="Anna",event_id="A")
        d.respond("It can separate liquids.",speaker="Clara",event_id="A")
        d.respond("It can separate liquids.",speaker="Anna",event_id="B")
        self.assertEqual(d.counts()["construction_examples"],2)
        d.close()
    def test_alias_and_paraphrase(self):
        d=Doctor(":memory:")
        d.respond("A millstream is a channel carrying water to a mill.")
        d.respond("Mill race is another name for millstream.")
        self.assertIn("channel carrying water",d.respond("What's a mill race?"))
        self.assertEqual(d.counts()["lexical_aliases"],1)
        d.close()
    def test_partner_preferences_not_self_or_other(self):
        d=Doctor(":memory:")
        d.respond("I prefer tea.",speaker="Anna")
        self.assertIn("tea",d.respond("What do I prefer?",speaker="Anna"))
        self.assertNotIn("tea",d.respond("What do I prefer?",speaker="Clara"))
        d.close()
    def test_ethical_boundary_and_guard(self):
        with self.assertRaises(DevelopmentBoundaryError): check_event({"approximate_date":"1859-08"})
        with self.assertRaises(DevelopmentBoundaryError): check_teacher_line("You are worthless.")
        self.assertEqual(check_teacher_line("I disagree with your measurements."),"I disagree with your measurements.")
        event=load_events()[0]
        d=Doctor(":memory:")
        with self.assertRaises(DevelopmentBoundaryError):
            run_event(d,event,lambda e,h:("Father","I will humiliate you."),3)
        self.assertEqual(d.counts()["turns"],0)
        self.assertEqual(d.db.execute("SELECT completed FROM replay").fetchone()[0],0)
        d.close()
    def test_ordinary_followup_and_reflection(self):
        d=Doctor(":memory:")
        self.assertIn("your",d.respond("I enjoy my books."))
        self.assertNotIn("lost me",d.respond("Why?"))
        d.close()

if __name__=="__main__": unittest.main()
