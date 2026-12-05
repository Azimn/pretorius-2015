import tempfile
import unittest
from pathlib import Path
from pretorius import Doctor,SEED
from replay import load_events,run_event,scripted

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"doctor.db"
        self.d=Doctor(self.path,seed=42)
    def tearDown(self):
        self.d.close()
        self.tmp.cleanup()
    def test_novel_topic_acquires_persistent_rule(self):
        self.assertIn("zelpharium",self.d.respond("What is zelpharium?").lower())
        self.assertEqual(self.d.counts()["rules"],0)
        self.d.respond("It is a fictional mineral.")
        self.assertEqual(self.d.counts()["rules"],1)
        self.d.close()
        self.d=Doctor(self.path,seed=1)
        self.assertIn("fictional mineral",self.d.respond("Have you heard of zelpharium?"))
        self.assertIn("fictional mineral",self.d.respond("Tell me about zelpharium."))
        self.assertEqual(self.d.counts()["rules"],1)
    def test_frozen_control(self):
        self.d.learn=False
        self.d.respond("What is zelpharium?")
        self.d.respond("It is a fictional mineral.")
        self.assertEqual(self.d.counts()["rules"],0)
        self.assertNotIn("fictional mineral",self.d.respond("Tell me about zelpharium."))
    def test_no_cross_partner_pronoun(self):
        self.d.respond("What is zelpharium?",speaker="Anna")
        self.d.respond("It is a fictional mineral.",speaker="Clara")
        self.assertEqual(self.d.counts()["facts"],0)
    def test_contradiction_not_overwritten(self):
        self.d.respond("Zelpharium is a fictional mineral.")
        reply=self.d.respond("Zelpharium is a fruit.")
        self.assertIn("difference",reply)
        self.assertEqual(self.d.known("zelpharium")["value"],"a fictional mineral")
    def test_uncertain_claim_not_learned(self):
        self.d.respond("Zelpharium is perhaps a mineral.")
        self.d.respond("Zelpharium is not a mineral.")
        self.assertEqual(self.d.counts()["facts"],0)
    def test_identity_not_unknown(self):
        self.assertIn("Septimus Pretorius",self.d.respond("What is your name?"))
    def test_repeat_control(self):
        a=self.d.respond("Hello")
        b=self.d.respond("Hello")
        self.assertNotEqual(a,b)
    def test_speaker_provenance(self):
        self.d.respond("Zelpharium is a fictional mineral.",speaker="Anna",event_id="E99",origin="simulated_dialogue")
        f=self.d.known("zelpharium")
        self.assertEqual((f["speaker"],f["event_id"]),("Anna","E99"))
    def test_archive(self):
        ev=load_events()
        self.assertEqual(len(ev),450)
        self.assertEqual(ev[0]["event_id"],"E09-001")
        self.assertEqual(ev[-1]["event_id"],"E05-021")
    def test_replay_idempotency(self):
        ev=load_events()[0]
        self.assertEqual(len(run_event(self.d,ev,scripted,3)),1)
        self.assertEqual(run_event(self.d,ev,scripted,3),[])
        self.assertEqual(self.d.counts()["turns"],1)
        row=self.d.db.execute("SELECT event_id,origin FROM turns").fetchone()
        self.assertEqual(row[0],ev["event_id"])
    def test_resume_interrupted_event(self):
        ev=load_events()[0]
        def fail(e,h):
            if h: raise RuntimeError("interrupted")
            return "Greta Falk","Zelpharium is a fictional mineral."
        with self.assertRaises(RuntimeError): run_event(self.d,ev,fail,3)
        self.assertEqual(self.d.counts()["turns"],1)
        def finish(e,h):
            self.assertEqual(len(h),1)
            return None
        run_event(self.d,ev,finish,3)
        self.assertEqual(self.d.counts()["turns"],1)

if __name__=="__main__": unittest.main()
