"""Recognize conversational uptake without treating it as assent or a fact."""
import re
from pach_motive_undecided import MotiveUndecidedVisit
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_habits import clauses
from pach_opinions500 import BANK

OPINION_ACKNOWLEDGMENT = "hybrid-integrated-opinion-acknowledgment-offline"

_MOVES = (
    (r"i see (?:your point|what you mean)", "understanding",
     "Good. We needn't go over the argument again."),
    (r"that is a fair distinction|that's a fair distinction", "distinction",
     "A distinction worth keeping, I think."),
    (r"i (?:hadn't|had not) thought of it that way", "novel_perspective",
     "Well, there is some pleasure in looking at a thing from the other side."),
)

def opinion_acknowledgment(raw):
    """Admit only explicit single-clause uptake; never infer durable agreement."""
    if not single_statement(raw):
        return None
    for pattern, kind, line in _MOVES:
        if re.fullmatch(pattern, clean(raw), re.I):
            return kind, line
    return None

class OpinionAcknowledgmentVisit(MotiveUndecidedVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._opinion_ack = None

    def turn(self, text):
        raw = text.strip()
        before = self._question_binding()
        pending, self._opinion_ack = self._opinion_ack, None
        reply, trace = super().turn(text)
        topic = self.bank_topic
        if (trace.get("route") == "opinion500" and topic in BANK
                and len(clauses(raw)) == 1 and trace.get("covered") == [0]
                and trace.get("unhandled") == [] and len(trace.get("retrieved", [])) == 1
                and trace["retrieved"][0].startswith(BANK[topic].id + ":")):
            self._opinion_ack = (self._question_binding(), topic, frozenset(self.bank_used))
        if not (pending and pending[0] == before and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)):
            return reply, trace
        result = opinion_acknowledgment(raw)
        if result is None:
            return reply, trace
        kind, line = result
        _, topic, used = pending
        self.history[-1] = (raw, line)
        # Acknowledgment is not a new question or a repeat license. Restore
        # the existing opinion's optional followup budget for the next turn.
        self.bank_topic = topic
        self.bank_used = set(used)
        self._missed_answer = None
        trace.update(route="opinion_acknowledgment", superseded_route="repair",
                     retrieved=[BANK[topic].id + ":ack:" + kind], covered=[0], unhandled=[],
                     acknowledgment_kind=kind, basis_reply=before[2][1],
                     topic_retained=True, durable_preference=False, verified_fact=False,
                     commitment_created=False, assent_inferred=False)
        return line, trace
