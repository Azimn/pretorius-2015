import unittest
from pach_semantic_judgment import question_intent, semantic_judgment
class TestSemanticJudgment(unittest.TestCase):
    def test_composition(self):
        for ref in ("this","that","the evidence","the proof"):
            for aux in ("does","would","could"):
                for verb in ("convince","satisfy"):
                    self.assertEqual(question_intent(f"{aux} {ref} {verb} you?"),"insufficient")
        for quant in ("more","further","other","additional"):
            for noun in ("evidence","proof","information"):
                for verb in ("need","require","want"):
                    self.assertEqual(question_intent(f"what {quant} {noun} would you {verb}?"),"further_evidence")
    def test_reject(self):
        for text in ('Does that not convince you?', 'Does this convince him?',
                     'Does the weather convince you?', '"Does this convince you?"',
                     'Does this convince you? Fetch a chair.', 'Does this convince you',
                     'What other evidence would he need?', 'What is still missing and why?',
                     'What more would you want about the weather?', 'Does this convince you and him?'):
            self.assertIsNone(question_intent(text),text)
    def test_source_gate(self):
        for topic,source,detail in [('unrelated','reported_eyewitness','He saw the needle move.'),
            ('discovery named for its sponsor','verified','He saw the needle move.'),
            ('discovery named for its sponsor','reported_eyewitness','He was there.')]:
            self.assertIsNone(semantic_judgment('Does this convince you?',topic,source,detail))
    def test_actor_and_consumption(self):
        from pathlib import Path
        import json
        from pach import Individual
        from pach_semantic_judgment import SemanticJudgmentVisit
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-semantic-judgment/cases.json').read_text())
        shared=Individual()
        first=SemanticJudgmentVisit(shared,'first')
        second=SemanticJudgmentVisit(shared,'second')
        for text in cases['dev-0-eye-0'][:-1]:
            _,trace=first.turn(text)
        self.assertEqual(trace['route'],'claim_detail')
        self.assertNotEqual(second.turn('Would that satisfy you?')[1]['route'],'detail_judgment')
        self.assertEqual(first.turn('Would that satisfy you?')[1]['route'],'detail_judgment')
        self.assertNotEqual(first.turn('Would that satisfy you?')[1]['route'],'detail_judgment')
