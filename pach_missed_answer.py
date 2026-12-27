"""Bounded repair of a missed answer to the Doctor's own delivered question.

A visitor's explicit correction does not establish what the answer meant.
The Doctor acknowledges the conversational error and reopens the exact
question once. This is visit-local state, not an acquired personal fact.
"""
from dataclasses import replace
import re

from pach_habits import clauses
from pach_observation import clean, _QUOTED
from pach_question_return import QuestionReturnVisit

MISSED_ANSWER = "hybrid-integrated-missed-answer-offline"
CORRECTION = r"i was answering (?:your question|you)|that was my answer(?: to your question)?"
ACK = "Quite right. I mistook your answer for a question. "

def single_statement(raw):
    return len(clauses(raw)) == 1 and not _QUOTED.search(raw) and not raw.endswith("?")

class MissedAnswerVisit(QuestionReturnVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._missed_answer = None

    def turn(self, text):
        pending = self._question_slot
        missed, self._missed_answer = self._missed_answer, None
        prior = self._question_binding()
        raw = text.strip()
        reply, trace = super().turn(text)
        eligible = (single_statement(raw) and trace.get("route") == "repair"
                    and trace.get("calls") == 0 and self.history[-1] == (raw, reply))
        if (eligible and missed and missed[0] == prior
                and re.fullmatch(CORRECTION, clean(raw), re.I)):
            _, slot, origin, answer = missed
            line = ACK + slot.question
            self.history[-1] = (raw, line)
            self._question_slot = (self._question_binding(),
                                   replace(slot, question=line), origin)
            trace.update(route="missed_answer_correction", superseded_route="repair",
                         retrieved=["habit:" + slot.habit + ":missed_answer"],
                         covered=[0], unhandled=[], question=slot.question,
                         origin=origin, missed_answer=answer,
                         subject=slot.kind, answer_source="visitor_statement",
                         verified_fact=False, retry_limit=1)
            return line, trace
        # Never create a second repair opportunity after a reopened question.
        # Only a delivered original habit question can give rise to this state.
        if (eligible and pending and pending[0] == prior
                and not pending[1].question.startswith(ACK)
                and not re.fullmatch(CORRECTION, clean(raw), re.I)):
            _, slot, origin = pending
            self._missed_answer = (self._question_binding(), slot, origin, raw)
        return reply, trace
