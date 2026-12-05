import tempfile
import unittest
from pathlib import Path
from pretorius import Doctor
from style import phase
from replay import run_event

def scene(d,eid,date,utterance,speaker="Heller"):
    event={"event_id":eid,"approximate_date":date,"participants":[speaker,"Septimus Pretorius"]}
    run_event(d,event,lambda e,h:(speaker,utterance) if not h else None,1)

class StyleTests(unittest.TestCase):
    def test_formative_exposure_and_transfer_after_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"doctor.db"
            d=Doctor(path,seed=1)
            scene(d,"E1","1860-01","Pray, what is a millstream?")
            self.assertEqual(d.counts()["style_habits"],0)
            scene(d,"E2","1861-01","Pray, what is a telescope?")
            self.assertEqual(d.counts()["style_habits"],1)
            self.assertEqual(d.counts()["style_uses"],0)
            d.close()
            d=Doctor(path,seed=1)
            replies=[d.respond("I like books.",speaker="Visitor") for _ in range(10)]
            self.assertTrue(any(x.startswith("Pray, ") for x in replies),replies)
            self.assertEqual(d.counts()["style_habits"],1)
            self.assertEqual(d.db.execute("SELECT utterance FROM turns WHERE event_id='E1'").fetchone()[0],"Pray, what is a millstream?")
            d.close()
    def test_adult_requires_more_independent_scenes(self):
        d=Doctor(":memory:")
        for i,x in enumerate(("glass","tea","books","water")):
            scene(d,str(i),"1880-01","Now then, what is "+x+"?")
            self.assertEqual(d.counts()["style_habits"],int(i==3))
        d.close()
    def test_no_one_scene_or_duplicate_body_induction(self):
        d=Doctor(":memory:")
        e={"event_id":"E1","approximate_date":"1860-01"}
        lines=["Pray, what is glass?","Pray, what is water?"]
        run_event(d,e,lambda e,h:("Heller",lines[len(h)]),2)
        self.assertEqual(d.counts()["style_habits"],0)
        scene(d,"E2","1861-01","Pray, what is glass?")
        # Two independent scenes and two bodies now support it.
        self.assertEqual(d.counts()["style_habits"],1)
        d.close()
        d=Doctor(":memory:")
        scene(d,"E1","1860-01","Pray, what is glass?")
        scene(d,"E2","1861-01","Pray, what is glass?")
        self.assertEqual(d.counts()["style_habits"],0)
        d.close()
    def test_modern_chat_does_not_alter_voice(self):
        d=Doctor(":memory:",seed=1)
        for i in range(12):
            d.respond("Yo dog, what's up?",speaker="Modern visitor")
            d.respond("Well then, what is a thing?",speaker="Modern visitor")
        self.assertEqual(d.counts()["style_habits"],0)
        self.assertEqual(d.counts()["style_exposures"],0)
        d.respond("Yo dog means an informal greeting.")
        self.assertIn("informal greeting",d.respond("What is yo dog?"))
        self.assertEqual(d.counts()["style_habits"],0)
        d.close()
    def test_seal_preserves_knowledge_learning(self):
        d=Doctor(":memory:")
        scene(d,"E1","1860-01","Pray, what is glass?")
        scene(d,"E2","1861-01","Pray, what is water?")
        d.style.seal()
        for i,x in enumerate(("glass","tea","books","water")):
            scene(d,"S"+str(i),"1880-01","Now then, what is "+x+"?")
        self.assertTrue(d.style.sealed())
        self.assertEqual(d.counts()["style_habits"],1)
        d.respond("Zelpharium is a fictional mineral.")
        self.assertIn("fictional mineral",d.respond("What is zelpharium?"))
        d.close()
    def test_frozen_and_unreviewed_markers(self):
        d=Doctor(":memory:",learn=False)
        scene(d,"E1","1860-01","Pray, what is glass?")
        scene(d,"E2","1861-01","Pray, what is water?")
        self.assertEqual(d.counts()["style_habits"],0)
        d.close()
        d=Doctor(":memory:")
        scene(d,"E1","1860-01","Yo dog, what is glass?")
        scene(d,"E2","1861-01","Yo dog, what is water?")
        self.assertEqual(d.counts()["style_habits"],0)
        self.assertIsNone(phase("1858-01"))
        self.assertIsNone(phase("1899-07"))
        d.close()

if __name__=="__main__": unittest.main()
