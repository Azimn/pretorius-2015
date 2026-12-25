"""Respond to a reported material constraint after the actual presswork exchange.

The statement is visitor testimony, not a verified fact or a task. One adjacent
clarification may refine the same limitation; no belief or world-state writes.
"""
import re
from pach_topic_reentry import TopicReentryVisit
from pach_missed_answer import single_statement
from pach_observation import clean

MATERIAL_LIMITATION = "hybrid-integrated-material-limitation-offline"
REPORTS = (
    (r"(?:but )?my employer (?:will not|won't|refuses to) replace the worn (?:sorts|type)",
     "replacement_refused", "If the sorts are worn, the press cannot make them new. I should be tempted to show him a bad impression rather than argue the matter in the abstract."),
    (r"(?:but )?the worn (?:sorts|type) cannot be replaced",
     "replacement_unavailable", "Then one must distinguish the faults of the type from those of the press. There is no merit in correcting the wrong defect."),
)
CLARIFY = r"(?:it is the worn (?:sorts|type) that trouble(?:s)? me|the worn (?:sorts|type) is the difficulty)"
KEY = ("printing", "presswork", "knowledge")

class MaterialLimitationVisit(TopicReentryVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._material_limitation = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._material_limitation = self._material_limitation, None
        raw = text.strip()
        reply, trace = super().turn(text)
        key = (trace.get("subject"), trace.get("answer_kind"), trace.get("question_kind"))
        if trace.get("route") == "reciprocal_interest" and key == KEY:
            self._material_limitation = (self._question_binding(), "report", None, None)
        if not (pending and pending[0] == prior and single_statement(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        _, phase, kind, source_report = pending
        body = clean(raw)
        if phase == "report":
            selected = next(((k, line) for pattern, k, line in REPORTS
                             if re.fullmatch(pattern, body, re.I)), None)
            if selected is None:
                return reply, trace
            kind, line = selected
            source_report = raw
            route = "material_limitation"
        elif phase == "clarification" and re.fullmatch(CLARIFY, body, re.I):
            line = "Then examine the faces of the letters. A proof may disclose the damage, but it will not restore a single serif."
            route = "material_clarification"
        elif phase == "clarification" and re.fullmatch(r"i see|i understand", body, re.I):
            line = "Very well. Let the impression speak for itself."
            route = "material_acknowledgment"
        else:
            return reply, trace
        self.history[-1] = (raw, line)
        if phase == "report":
            self._material_limitation = (self._question_binding(), "clarification", kind, source_report)
        trace.update(route=route, superseded_route="repair",
                     retrieved=[route+":"+kind], covered=[0], unhandled=[],
                     subject=KEY[0], answer_kind=KEY[1], question_kind=KEY[2],
                     limitation_kind=kind, visitor_report=source_report,
                     previous_turn=prior[2][0], basis_reply=prior[2][1],
                     answer_source="visitor_statement", verified_fact=False,
                     commitment_created=False)
        return line, trace
