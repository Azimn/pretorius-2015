import json
from pathlib import Path
import unittest
from pach import Individual
from pach_topic_reentry import TopicReentryVisit
from pach_material_limitation import MaterialLimitationVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-material-limitation/cases.json").read_text())
REPORT={"wilfred","paraphrase","no-employer","repeat-report","repeat-clar","detour-after","quoted-clar","clar-question","clar-other","clar-negation","clar-compound"}
CLAR={"wilfred","paraphrase","no-employer","repeat-clar"}
class MaterialLimitationTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=TopicReentryVisit(Individual(),name),MaterialLimitationVisit(Individual(),name)
                traces=[]
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    traces.append(bt)
                    self.assertEqual(b.history[-1],(text,br));self.assertEqual(bt["calls"],0)
                    if name not in REPORT:
                        self.assertEqual(ar,br)
                        at.pop("elapsed_ms",None);bt.pop("elapsed_ms",None);self.assertEqual(at,bt)
                    if bt["route"] in ("material_limitation","material_clarification"):
                        self.assertEqual(at["route"],"repair")
                        self.assertFalse(bt["verified_fact"]);self.assertFalse(bt["commitment_created"])
                        self.assertEqual(bt["previous_turn"],b.history[-2][0])
                        self.assertEqual(bt["basis_reply"],b.history[-2][1])
                        self.assertEqual(bt["visitor_report"],turns[3])
                self.assertEqual(sum(t["route"]=="material_limitation" for t in traces),int(name in REPORT))
                self.assertEqual(sum(t["route"]=="material_clarification" for t in traces),int(name in CLAR))
    def test_custody(self):
        for phase in (3,4):
            for mutation in ("visitor","pair","length","fresh"):
                v=MaterialLimitationVisit(Individual(),"Ada")
                turns=CASES["wilfred"]
                for text in turns[:phase]:v.turn(text)
                if mutation=="visitor":v.visitor="Other"
                elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length":v.history.insert(0,("extra","turn"))
                else:v=MaterialLimitationVisit(Individual(),"Ada")
                self.assertNotIn(v.turn(turns[phase])[1]["route"],("material_limitation","material_clarification"))
    def test_acknowledgment(self):
        cases=json.loads(Path("evaluation/evidence/2026-12-25-material-limitation/ack_cases.json").read_text())
        for name,turns in cases.items():
            v=MaterialLimitationVisit(Individual(),name)
            traces=[v.turn(text)[1] for text in turns]
            accepted=[t for t in traces if t["route"]=="material_acknowledgment"]
            self.assertEqual(len(accepted),int(name in ("ack","ack-repeat")))
            for t in accepted:
                self.assertFalse(t["verified_fact"]);self.assertFalse(t["commitment_created"])
