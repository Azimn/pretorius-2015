"""Real offline delivery and topic custody, not model or human ratings."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_public_thread import PUBLIC
from pach_opinions500 import BANK, REJOINDERS

PREFIX=("Can we discuss repaired clocks?", "Do go on.", "Actually, let us leave clocks alone.")
POSITIVE=("Have you ever tried painting?", "Do you enjoy painting?", "Are you fond of painting?",
          "Do you take pleasure in painting?", "Do you like to paint?", "Are you fond of drawing?",
          "Do you enjoy drawing?")
NEGATIVE=('She asked, "Do you enjoy painting?"', "Does Henry enjoy painting?",
          "I do not enjoy painting.", "Do you enjoy repairing clocks?",
          "If you enjoy painting, why not paint?", "Do you enjoy painting, and do you trust me?",
          "Do you not enjoy painting?", "Are you fond of painting the ceiling?",
          "Does the visitor like to paint?")
CARD=PUBLIC["painting"]
CLOCK=BANK["repaired clock"].speech
WHY=REJOINDERS["repaired clock","why"]

def record(v, raw):
    before=len(v.history)
    r,t=v.turn(raw)
    assert len(v.history)==before+1 and v.history[-1]==(raw,r)
    return {"input":raw,"reply":r,"route":t.get("route"),"retrieved":t.get("retrieved",[]),
            "calls":t.get("calls"),"active":getattr(v.public_thread,"key",None)}

def cases():
    for i,q in enumerate(POSITIVE):
        yield "positive"+str(i), PREFIX, [q,"Tell me more.","What else?","Tell me more."],True
    yield "fresh", (), ["Do you enjoy painting?","Could you say a little more?","And then?","Tell me more."],True
    for i,q in enumerate(NEGATIVE):
        yield "negative"+str(i),PREFIX,[q,"Tell me more."],False
    yield "release",PREFIX,["Do you enjoy painting?","Never mind.","Tell me more."],True
    yield "switch",PREFIX,["Are you fond of drawing?","Do you enjoy repairing clocks?","Tell me more."],True

class TopicCustodyTests(unittest.TestCase):
    def test_positive_delivered_detail_and_exhaustion(self):
        for name,prefix,turns,positive in cases():
            if not positive or name in ("release","switch"):
                continue
            with self.subTest(name=name):
                v=RecollectionVisit(Individual(),"Guest")
                rows=[record(v,s) for s in (*prefix,*turns)]
                self.assertTrue(all(r["calls"]==0 for r in rows))
                a,b,c,d=rows[-4:]
                self.assertIn(a["reply"],CARD.opening)
                self.assertEqual(a["active"],"painting")
                self.assertEqual({b["reply"],c["reply"]},set(CARD.detail))
                self.assertEqual([b["active"],c["active"]],["painting","painting"])
                self.assertIsNone(d["active"])
                self.assertNotIn(d["reply"],CARD.detail+CARD.opening)
                self.assertTrue(all(r["reply"] not in (CLOCK,WHY) for r in rows[len(prefix):]))
    def test_negative_scope_no_clock_restart(self):
        for name,prefix,turns,positive in cases():
            if positive: continue
            with self.subTest(name=name):
                v=RecollectionVisit(Individual(),"Guest")
                rows=[record(v,s) for s in (*prefix,*turns)]
                for row in rows[-2:]:
                    self.assertNotEqual(row["active"],"painting")
                    self.assertNotIn(row["reply"],CARD.detail+CARD.opening+(CLOCK,WHY))
    def test_release_switch_and_other_visitor(self):
        for name,prefix,turns,positive in cases():
            if name not in ("release","switch"): continue
            with self.subTest(name=name):
                v=RecollectionVisit(Individual(),"Guest")
                rows=[record(v,s) for s in (*prefix,*turns)]
                self.assertIn(rows[-3]["reply"],CARD.opening)
                for row in rows[-2:]:
                    self.assertNotEqual(row["active"],"painting")
                    self.assertNotIn(row["reply"],CARD.detail+CARD.opening+(CLOCK,WHY))
                other=RecollectionVisit(v.individual,"Elizabeth")
                row=record(other,"Tell me more.")
                self.assertNotIn(row["reply"],CARD.detail+CARD.opening)

if __name__=="__main__":
    unittest.main()
