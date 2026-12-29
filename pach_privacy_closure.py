"""Bounded visitor-directed closure after an actual quiet-company decline.

A distinct privacy statement may extend the immediately preceding decline once;
a subsequent explicit inability to elaborate may close that exchange once.
Never replace substantive routes, open a new subject, or retain a durable fact.
"""
import re
from pach_quiet_company import QuietCompanyVisit
from pach_observation import _QUOTED

PRIVACY_CLOSURE = "hybrid-integrated-privacy-closure-offline"
_PRIVACY = re.compile(r"i would (?:rather not (?:discuss the details|go into it)|prefer to keep (?:that|it) to myself)[.!]?", re.I)
_FINAL = re.compile(r"(?:i(?: am|'m) not sure i can tell you more about that|i cannot tell you any more about it|i have nothing further to say about it)[.!]?", re.I)

def privacy_move(raw, stage):
    raw = raw.replace("’", "'")
    if _QUOTED.search(raw):
        return False
    return bool((_PRIVACY if stage == 1 else _FINAL).fullmatch(raw)) if stage in (1, 2) else False

class PrivacyClosureVisit(QuietCompanyVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._privacy_receipt = None

    def turn(self, text):
        pending, self._privacy_receipt = self._privacy_receipt, None
        prior = self._question_binding()
        raw = text.strip()
        reply, trace = super().turn(text)
        if trace.get("route") == "quiet_company_decline":
            self._privacy_receipt = (self._question_binding(), 1)
            return reply, trace
        if not (pending and pending[0] == prior and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)
                and raw.casefold().rstrip(".!") != prior[2][0].casefold().rstrip(".!")
                and privacy_move(raw, pending[1])):
            return reply, trace
        stage = pending[1]
        line = "Then we shall leave it there." if stage == 1 else "Quite. The subject is closed."
        self.history[-1] = (raw, line)
        trace.update(route="privacy_closure_" + str(stage), superseded_route="repair",
                     retrieved=["social:privacy_closure:" + str(stage)], covered=[0],
                     unhandled=[], answer_source="visitor_statement", verified_fact=False,
                     commitment_created=False, physical_action=False)
        if stage == 1:
            self._privacy_receipt = (self._question_binding(), 2)
        return line, trace
