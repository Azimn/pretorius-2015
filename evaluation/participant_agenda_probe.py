"""Portable eligibility experiment, not a Pretorius runtime patch.
Source: https://tads.dev/docs/adv3/doc/libref/object/ConvAgendaItem.html
Source module actor.t:5608; revision/license not verified; no upstream code copied.
Project evidence: evaluation/evidence/henry-visit-20261216.md, HENRY-06/07.
Adapter must supply trusted IDs and existing act classification, not infer from text.
"""
from dataclasses import dataclass
import unittest

@dataclass(frozen=True)
class Turn:
    speaker: str
    addressee: str
    act: str
    topic: str
    addressed_this_turn: bool

@dataclass(frozen=True)
class Agenda:
    target: str
    topic: str


def eligible(turn, agenda, actor='pretorius'):
    return (turn.speaker == agenda.target and turn.addressee == actor
            and not turn.addressed_this_turn
            and turn.act == 'idle' and turn.topic == agenda.topic)

class Controls(unittest.TestCase):
    def test_matrix(self):
        agenda = Agenda('henry', 'experiments')
        cases = [
            (Turn('henry','pretorius','idle','experiments',False), True),
            (Turn('rosa','pretorius','idle','experiments',False), False),
            (Turn('henry','rosa','idle','experiments',False), False),
            (Turn('henry','pretorius','correction','experiments',True), False),
            (Turn('henry','pretorius','question','experiments',True), False),
            (Turn('henry','pretorius','refusal','experiments',True), False),
            (Turn('henry','pretorius','idle','reading',False), False),
            (Turn('henry','pretorius','idle','experiments',True), False),
        ]
        for turn, expected in cases:
            with self.subTest(turn=turn):
                self.assertEqual(eligible(turn, agenda), expected)

if __name__ == '__main__':
    unittest.main(verbosity=2)
