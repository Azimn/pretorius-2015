import json
from pathlib import Path
import unittest
from pach import Individual
from pach_objection_acknowledgment import ObjectionAcknowledgmentVisit
from pach_topic_reentry import TopicReentryVisit

CASES=json.loads(Path("evaluation/evidence/2026-12-25-topic-reentry/cases.json").read_text())
TARGETS={"dora-return","proof-to-press","press-to-proof","ink-repeat","painting-return","painting-repeat","parting-return","alternate-disclosure","slot-detour","slot-repeat","unknown-answer"}
class TopicReentryTests(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            with self.subTest(name=name):
                a,b=ObjectionAcknowledgmentVisit(Individual(),name),TopicReentryVisit(Individual(),name)
                traces=[]
                for text in turns:
                    ar,at=a.turn(text);br,bt=b.turn(text)
                    traces.append(bt)
                    self.assertEqual(b.history[-1],(text,br));self.assertEqual(bt["calls"],0)
                    if name not in TARGETS:
                        self.assertEqual(ar,br)
                        at.pop("elapsed_ms",None);bt.pop("elapsed_ms",None);self.assertEqual(at,bt)
                    if bt["route"]=="topic_reentry":
                        self.assertEqual(tuple(bt["greeting"]),b.history[-2])
                        self.assertFalse(bt["verified_fact"]);self.assertFalse(bt["commitment_created"])
                r=[t for t in traces if t["route"]=="topic_reentry"]
                self.assertEqual(len(r),int(name in TARGETS))
                if name in {"slot-detour","slot-repeat","unknown-answer"}:
                    self.assertEqual(traces[-1]["route"],"repair")
                if name=="dora-return":
                    self.assertEqual([t["route"] for t in traces[-6:-1]],["topic_reentry","question_return","reciprocal_interest","reciprocal_objection","objection_acknowledgment"])
    def test_custody(self):
        for phase in (5,6):
            for mutation in ("visitor","pair","length","fresh"):
                v=TopicReentryVisit(Individual(),"Ada")
                turns=CASES["dora-return"]
                for text in turns[:phase]:v.turn(text)
                if mutation=="visitor":v.visitor="Other"
                elif mutation=="pair":v.history[-1]=(v.history[-1][0],"changed")
                elif mutation=="length":v.history.insert(0,("extra","turn"))
                else:v=TopicReentryVisit(Individual(),"Ada")
                for text in turns[phase:7]:
                    self.assertNotEqual(v.turn(text)[1]["route"],"topic_reentry")
                self.assertNotEqual(v.turn(turns[7])[1]["route"],"question_return" if mutation!="fresh" else "topic_reentry")
