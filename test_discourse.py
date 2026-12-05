import unittest
import tempfile
from pathlib import Path
from pretorius import Doctor

class DiscourseTests(unittest.TestCase):
    def test_natural_report_and_context(self):
        d=Doctor(":memory:",seed=1)
        reply=d.respond("I have brought a drawing of the millstream.",speaker="Greta")
        self.assertIn("drawing of the millstream",reply)
        self.assertIn("drawing of the millstream",d.respond("Why do you ask?",speaker="Greta"))
        self.assertIn("drawing of the millstream",d.respond("What did I bring?",speaker="Greta"))
        self.assertNotIn("drawing of the millstream",d.respond("What did I bring?",speaker="Clara"))
        d.close()
    def test_productive_action_across_people(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"doctor.db"
            d=Doctor(p)
            d.respond("I found a brass key.",speaker="Kappel")
            self.assertEqual(d.counts()["discourse_patterns"],0)
            d.respond("I found a missing page.",speaker="Clara")
            self.assertEqual(d.counts()["discourse_patterns"],1)
            d.close()
            d=Doctor(p)
            self.assertIn("brass key",d.respond("What did Kappel find?"))
            self.assertIn("missing page",d.respond("What did Clara find?"))
            self.assertIn("haven't been told",d.respond("What did Anna find?"))
            d.close()
    def test_nonexact_topic_and_provenance(self):
        d=Doctor(":memory:")
        d.respond("I wrote a letter about the boundary dispute.",speaker="Greta",event_id="E1")
        self.assertIn("boundary dispute",d.respond("What did I tell you about the boundary dispute?",speaker="Greta",event_id="E2"))
        self.assertNotIn("boundary dispute",d.respond("What did I tell you about the boundary dispute?",speaker="Anna"))
        row=d.db.execute("SELECT event_id,source_turn,hits FROM discourse_reports").fetchone()
        self.assertEqual(row["event_id"],"E1")
        self.assertGreater(row["hits"],0)
        d.close()
    def test_frozen_uncertainty_and_context(self):
        d=Doctor(":memory:",learn=False)
        d.respond("I found a brass key.",speaker="Kappel")
        self.assertEqual(d.counts()["discourse_reports"],0)
        self.assertNotIn("brass key",d.respond("What did I find?",speaker="Kappel"))
        d.close()
        d=Doctor(":memory:")
        d.respond("I found perhaps a key.")
        d.respond("I never found a key.")
        self.assertEqual(d.counts()["discourse_reports"],0)
        d.respond("I brought a drawing.",event_id="E1")
        self.assertNotIn("drawing",d.respond("Why do you ask?",event_id="E2"))
        d.close()
    def test_plain_speech_acts(self):
        d=Doctor(":memory:")
        for utterance in ("I think the measurement is incorrect.","I cannot hear the lecturer.","We should take another measurement.","The apparatus was damaged."):
            d.respond(utterance)
            rid=d.db.execute("SELECT rule_id FROM turns ORDER BY id DESC LIMIT 1").fetchone()[0]
            self.assertTrue(rid.startswith("discourse:"),rid)
        d.close()

if __name__=="__main__": unittest.main()
