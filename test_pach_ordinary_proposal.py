"""Check candidate eligibility, boundaries and truthful conversational history."""
import json
from pathlib import Path
import unittest

from pach import Individual
from pach_acoustic_correction import AcousticCorrectionVisit
from pach_ordinary_proposal import OrdinaryProposalVisit

CASES = Path(__file__).parent / "evaluation/evidence/2026-12-14-ordinary-proposal/probes.json"


class OrdinaryProposalTests(unittest.TestCase):
    def test_scoped_proposals(self):
        for name, inputs in json.loads(CASES.read_text()).items():
            with self.subTest(case=name):
                base = AcousticCorrectionVisit(Individual(), name)
                visit = OrdinaryProposalVisit(Individual(), name)
                for index, utterance in enumerate(inputs):
                    expected = base.turn(utterance)
                    reply, trace = visit.turn(utterance)
                    if name.startswith("fit/") and index == len(inputs) - 1:
                        self.assertEqual(trace["route"], "ordinary_proposal")
                        self.assertFalse(trace["cause_confirmed"])
                        self.assertEqual(trace["calls"], 0)
                        self.assertEqual(visit.history[-1], (utterance, reply))
                        self.assertNotEqual(reply, expected[0])
                        self.assertNotEqual(visit.turn(utterance)[1]["route"], "ordinary_proposal")
                    else:
                        self.assertEqual(reply, expected[0])
                        self.assertEqual(
                            {k: v for k, v in trace.items() if k != "elapsed_ms"},
                            {k: v for k, v in expected[1].items() if k != "elapsed_ms"},
                        )

    def test_separate_sessions_and_no_persistent_facts(self):
        visit = OrdinaryProposalVisit(Individual(), "a")
        visit.turn("The bread was brown outside but the centre was raw.")
        first = visit.turn("Would a cooler oven help the loaf cook through?")
        second = OrdinaryProposalVisit(Individual(), "b").turn(
            "Would a cooler oven help the loaf cook through?"
        )
        self.assertEqual(first[1]["route"], "ordinary_proposal")
        self.assertNotEqual(second[1]["route"], "ordinary_proposal")
