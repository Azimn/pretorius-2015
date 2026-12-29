"""Bounded conversational release when a visitor cannot resolve an invitation."""
import re
from pach_clock_position import ClockPositionVisit
from pach_observation import _QUOTED

INVITATION_LIMITS = "hybrid-integrated-invitation-limits-offline"
_ASKED = {
    "An invitation is not a summons. Have you actually accepted?",
    "Past acquaintance need not entail perpetual attendance. Have you actually accepted?",
    "A perfectly respectable preference. Have you given your word to go?",
    "That depends upon whether you have already accepted. There is a difference between declining and withdrawing.",
}
_UNCERTAIN = re.compile(
    r"(?:i(?: am|'m) not sure i can tell you more about that"
    r"|i cannot say whether i accepted"
    r"|i (?:don't|do not) recall whether i gave my word"
    r"|i(?: am|'m) not sure whether i(?: have|'ve) accepted)[.!]?", re.I
)
LINE = "Then let us not invent an engagement. If you gave your word, it matters; if not, you are free to decline. There is no need to decide it here."

def invitation_limit(raw, promise, prior_reply):
    return (promise == "unknown" and prior_reply in _ASKED
            and not _QUOTED.search(raw) and bool(_UNCERTAIN.fullmatch(raw)))

class InvitationLimitsVisit(ClockPositionVisit):
    def turn(self, text):
        prior = self._question_binding()
        pending = self._obligation
        raw = text.strip()
        reply, trace = super().turn(text)
        if not (pending and pending[0] == prior and prior
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)
                and invitation_limit(raw.replace("’", "'"), pending[1].promise, prior[2][1])):
            return reply, trace
        self.history[-1] = (raw, LINE)
        self._obligation = None
        trace.update(route="invitation_limits", superseded_route="repair",
                     retrieved=["social_obligation:uncertainty_release"],
                     covered=[0], unhandled=[], answer_source="visitor_statement",
                     promise_status="unknown", discussion_closed=True,
                     verified_fact=False, commitment_created=False, physical_action=False)
        return LINE, trace
