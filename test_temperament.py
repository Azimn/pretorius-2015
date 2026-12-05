import tempfile
import unittest
from pathlib import Path
from pretorius import Doctor

class TemperamentTests(unittest.TestCase):
    def test_repetition_and_corroboration(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"doctor.db"
            d=Doctor(path)
            d.respond("Zelpharium is a mineral.",speaker="A")
            for _ in range(8): d.respond("Zelpharium is a fruit.",speaker="B")
            self.assertEqual(d.known("Zelpharium")["value"],"a mineral")
            d.respond("Zelpharium is a fruit.",speaker="C")
            self.assertEqual(d.known("Zelpharium")["value"],"a fruit")
            self.assertEqual(d.counts()["revision_events"],1)
            d.close()
            d=Doctor(path)
            self.assertIn("fruit",d.respond("What is zelpharium?"))
            self.assertEqual(d.known("Zelpharium")["revisions"],1)
            d.close()
    def test_asymmetric_plasticity(self):
        d=Doctor(":memory:")
        for i in range(2):
            d.respond("I tried recording every result and it helped by showing error "+str(i),speaker="Lab "+str(i))
            d.respond("I tried a clerical career and it helped by paying bill "+str(i),speaker="Clerk "+str(i))
        self.assertIn("failures",d.respond("How should we keep our experimental records?"))
        self.assertIn("nature of life",d.respond("What career do you want?"))
        self.assertEqual(d.counts()["stance_changes"],1)
        for i in range(2,6):
            d.respond("I tried a clerical career and it helped by paying bill "+str(i),speaker="Clerk "+str(i))
        self.assertIn("prepared to consider",d.respond("What career do you want?"))
        self.assertEqual(d.counts()["stance_changes"],2)
        d.close()
    def test_advice_and_echo_not_evidence(self):
        d=Doctor(":memory:")
        for _ in range(10): d.respond("You should choose a clerical career.")
        for i in range(10): d.respond("I tried recording every result and it helped by showing a mistake",speaker="Person "+str(i))
        self.assertEqual(d.counts()["stance_changes"],0)
        self.assertIn("not settled",d.respond("How should we keep our experimental records?"))
        d.close()
    def test_frozen(self):
        d=Doctor(":memory:",learn=False)
        for i in range(2): d.respond("I tried recording every result and it helped by showing error "+str(i),speaker=str(i))
        self.assertEqual(d.counts()["stance_evidence"],0)
        self.assertEqual(d.counts()["stance_changes"],0)
        d.close()
    def test_no_revision_without_distinct_sources(self):
        d=Doctor(":memory:")
        d.respond("Zelpharium is a mineral.",speaker="A")
        d.respond("Zelpharium is a fruit.",speaker="A")
        d.respond("Zelpharium is a fruit.",speaker="B")
        self.assertEqual(d.known("Zelpharium")["value"],"a mineral")
        d.close()

if __name__=="__main__": unittest.main()
