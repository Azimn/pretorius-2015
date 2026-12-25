"""One terminal rejoinder to a delivered, source-bound objection answer.

This is a conversation act, not a new fact, agreement score, or task.
"""
import re

from pach_reciprocal_objection import ReciprocalObjectionVisit
from pach_missed_answer import single_statement
from pach_observation import clean

OBJECTION_ACKNOWLEDGMENT = "hybrid-integrated-objection-acknowledgment-offline"
ACK = r"i see(?: your point| what you mean)?|i understand"
ASSENT = r"fair enough|quite right|that seems reasonable"
DISSENT = r"i (?:still disagree|cannot agree with that|can't agree with that)|that (?:does not convince me|is not right)"
START = r"(?:then )?i (?:shall|will) begin with the (sky|clouds|water)"

class ObjectionAcknowledgmentVisit(ReciprocalObjectionVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._objection_acknowledgment = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._objection_acknowledgment = self._objection_acknowledgment, None
        raw = text.strip()
        reply, trace = super().turn(text)
        if trace.get("route") == "reciprocal_objection":
            self._objection_acknowledgment = (self._question_binding(),
                trace["subject"], trace["answer_kind"], trace["objection_kind"])
        if not (pending and pending[0] == prior and single_statement(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        _, subject, answer, kind = pending
        body = clean(raw)
        selected = None
        if re.fullmatch(ACK, body, re.I):
            stance, line = "understanding", "Very well. I needn't repeat the argument."
        elif re.fullmatch(ASSENT, body, re.I):
            stance, line = "assent", "Then let us leave it there. I dislike proving the same proposition twice."
        elif re.fullmatch(DISSENT, body, re.I):
            stance, line = "dissent", "Then we differ. I shall require a better reason before I alter my opinion."
        elif (subject, answer, kind) == ("painting", "water_light", "preference") and (m := re.fullmatch(START, body, re.I)):
            selected = m.group(1)
            stance, line = "stated_subject_choice", "By all means. Give the " + selected + " the principal place; the rest must serve the composition."
        else:
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="objection_acknowledgment", superseded_route="repair",
                     retrieved=["objection_acknowledgment:"+stance],
                     covered=[0], unhandled=[], subject=subject, answer_kind=answer,
                     objection_kind=kind, stance=stance, selected_subject=selected,
                     previous_objection=prior[2][0], basis_reply=prior[2][1],
                     answer_source="visitor_statement", verified_fact=False,
                     commitment_created=False)
        return line, trace
