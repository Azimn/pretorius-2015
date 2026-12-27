"""Opt-in second observation after the doctor's actual return-step invitation."""
import re
from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_position_loss import PositionLossVisit

POSITION_RETURN = "hybrid-integrated-position-return-offline"
_INVITATION = "Try the same step back before we give it a name."
_RETURN = r"(?:when|as) i (?:stepped back|moved back|returned to my original position)"
_RESULTS = (
    (re.compile(r"it (?:went back|returned to its original position) " + _RETURN, re.I),
     "returned", "Back to its former position with you. Very interesting. It has followed you in both directions, but the source of the light is still a question."),
    (re.compile(r"it (?:stayed where it was|did not move) " + _RETURN, re.I),
     "stayed", "It did not follow you back. Then we mustn't make too much of the first movement. One trial is a poor foundation for a theory."),
)

class PositionReturnVisit(PositionLossVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._return_question = None

    def turn(self, text):
        pending, self._return_question = self._return_question, None
        control = self._pending_control
        raw = text.strip()
        prior = (self.visitor, (len(self.history), self.history[-1] if self.history else None))
        reply, trace = super().turn(text)
        if (control and control[0] == "position" and control[1].kind == "light"
                and control[1].cause == "a reflection"
                and trace.get("route") == "sensory_followthrough"
                and trace.get("stage") == "reported_result"
                and reply.endswith(_INVITATION) and self.history[-1] == (raw, reply)):
            self._return_question = (control[1], self.visitor, (len(self.history), self.history[-1] if self.history else None))
        if (not pending or prior != pending[1:] or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not raw or len(raw) > 1200
                or raw.endswith("?") or _QUOTED.search(raw) or len(clauses(raw)) != 1
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        for rule, outcome, line in _RESULTS:
            if rule.fullmatch(clean(self._recognition_text(raw))):
                reply, trace = self._record(raw, line, trace, "reported_return", "position", pending[0])
                trace.update(route="position_return", return_outcome=outcome)
                return reply, trace
        return reply, trace
