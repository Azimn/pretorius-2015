import tempfile
import unittest
from pathlib import Path
from pretorius import Doctor
from replay import load_events,run_event
from lifetime import ArchiveTeacher,cues,checkpoint,export

class LifetimeTests(unittest.TestCase):
    def test_report_rule_is_acquired_from_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"life.db"
            d=Doctor(p,seed=1)
            d.respond("About the blue ledger: Anna found a missing page.",speaker="Mathilde",event_id="E01")
            self.assertEqual(d.counts()["experience_rules"],1)
            d.close()
            d=Doctor(p,seed=1)
            self.assertIn("Anna found a missing page",d.respond("What do you recall about the blue ledger?",speaker="Visitor"))
            self.assertIn("Mathilde",d.respond("Do you remember the blue ledger?",speaker="Visitor"))
            d.close()
    def test_frozen_report_control(self):
        d=Doctor(":memory:",learn=False)
        d.respond("About the blue ledger: Anna found a missing page.")
        self.assertEqual(d.counts()["experience_rules"],0)
        self.assertNotIn("missing page",d.respond("Do you remember the blue ledger?"))
        d.close()
    def test_duplicate_report_does_not_create_another_rule(self):
        d=Doctor(":memory:")
        for _ in range(2): d.respond("About the blue ledger: Anna found a missing page.")
        self.assertEqual(d.counts()["experience_rules"],1)
        d.close()
    def test_full_archive_control(self):
        events=load_events()
        teacher=ArchiveTeacher(events)
        d=Doctor(":memory:",seed=2015)
        for event in events: run_event(d,event,teacher,24,"archive_dialogue_control")
        self.assertEqual(d.counts()["turns"],2700)
        self.assertEqual(d.counts()["replay"],450)
        self.assertGreater(d.counts()["experience_rules"],400)
        self.assertTrue(d.db.execute("SELECT count(*) FROM experience_rules WHERE hits>0").fetchone()[0]>400)
        with tempfile.TemporaryDirectory() as tmp:
            report=export(d,Path(tmp),{"teacher":"archive-control"})
            self.assertEqual(report["completed_events"],450)
            checkpoint(d,Path(tmp),events[-1],450,{})
            self.assertTrue((Path(tmp)/"checkpoint-450.sqlite3").exists())
        d.close()

if __name__=="__main__": unittest.main()
