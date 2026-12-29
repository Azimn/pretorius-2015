"""Opt-in quiet company: acknowledge an ordinary social need without interrogation.

Only an otherwise unhandled, explicit whole-turn social statement is eligible.
A follow-up must belong to the same visitor and exact immediately delivered
opening. No medical interpretation, world action, mood or persistent fact.
"""
import re
from pach_objection_transfer import ObjectionTransferVisit
from pach_observation import _QUOTED

QUIET_COMPANY = "hybrid-integrated-quiet-company-offline"
_DAY = (r"i (?:had|have had) (?:a|an) (?:rather |very )?"
        r"(?:long|tiring|exhausting|wearying) (?:day|morning|afternoon|evening|journey)")
_STATE = (r"i (?:am|feel) (?:rather |quite |very |a little )?(?:tired|weary|worn out|exhausted)"
          r"|i'm (?:rather |quite |very |a little )?(?:tired|weary|worn out|exhausted)")
_WISH = (r"(?:i )?(?:(?:do not|don't) much feel like talking"
         r"|would (?:prefer a little quiet|rather sit quietly))"
         r"|(?:find that )?conversation is a rather mixed blessing tonight")
_QUIET = re.compile(r"(?:(?:" + _DAY + "|" + _STATE + r") and (?:" + _WISH + r")"
                    r"|i (?:would (?:appreciate|be grateful for)|should like) "
                    r"(?:some quiet company|a few minutes of quiet|a little silence)"
                    r"|a little quiet company would be welcome)[.!]?", re.I)
_DECLINE = re.compile(r"(?:i would rather not discuss the details"
                      r"|i (?:don't|do not) much wish to explain"
                      r"|no need to ask me about it"
                      r"|i am not ill, merely tired)[.!]?", re.I)
_OPEN_LINES = ("Sit a moment. You needn't be entertaining.",
               "Take a chair. We've no need to hurry.")
_CLOSE_LINES = ("Very well. You owe me no explanation.",
                "Of course. We needn't discuss it.")
def quiet_opening(raw):
    return not _QUOTED.search(raw) and bool(_QUIET.fullmatch(raw.replace("’", "'")))

def quiet_decline(raw):
    return not _QUOTED.search(raw) and bool(_DECLINE.fullmatch(raw.replace("’", "'")))

class QuietCompanyVisit(ObjectionTransferVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._quiet_receipt = None

    def turn(self, text):
        raw = text.strip()
        prior = self._question_binding()
        pending, self._quiet_receipt = self._quiet_receipt, None
        reply, trace = super().turn(text)
        if not (trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        previous = {line for _, line in self.history[:-1][-2:]}
        if quiet_opening(raw):
            kind, lines = "opening", _OPEN_LINES
        elif pending and pending == prior and quiet_decline(raw):
            kind, lines = "decline", _CLOSE_LINES
        else:
            return reply, trace
        line = next((x for x in lines if x not in previous), None)
        if line is None:
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="quiet_company_" + kind, superseded_route="repair",
                     retrieved=["social:quiet_company:" + kind],
                     covered=[0], unhandled=[], answer_source="visitor_statement",
                     verified_fact=False, commitment_created=False,
                     physical_action=False)
        if kind == "opening":
            self._quiet_receipt = self._question_binding()
        return line, trace
