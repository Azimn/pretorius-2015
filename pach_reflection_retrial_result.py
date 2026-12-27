"""Source-scoped, two-step reported outcomes of a retrial. No physical effects."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_reflection_retrial import ReflectionRetrialVisit

REFLECTION_RETRIAL_RESULT = "hybrid-integrated-reflection-retrial-result-offline"
_AUTHORIZED = {"retrial_accept", "retrial_permission", "retrial_method"}
_FORWARD = re.compile(r"it moved (?:with me|when i did) again", re.I)
_RETURN = (
    (re.compile(r"it (?:stayed where it was|did not move) when i stepped back", re.I),
     "stayed", "The same peculiarity, twice. That is worth considerably more than the first report. I still should not like to give the light a name."),
    (re.compile(r"it (?:went back|returned to its original position) when i stepped back", re.I),
     "returned", "Ah! This time it followed you back. We have two quite different accounts of the return, then. A very inconvenient habit for a phenomenon."),
)


class ReflectionRetrialResultVisit(ReflectionRetrialVisit):
    """Only adjacent, visitor-bound reports can advance the proposed repeat."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._result = None

    def turn(self, text):
        pending, self._result = self._result, None
        raw = text.strip()
        prior = (self.visitor, len(self.history), self.history[-1] if self.history else None)
        reply, trace = super().turn(text)
        if (trace.get("route") == "reflection_retrial" and trace.get("stage") in _AUTHORIZED
                and trace.get("trial_completed") is False and not trace.get("cause_confirmed")
                and self.history[-1] == (raw, reply)):
            self._result = ((self.visitor, len(self.history), self.history[-1]),
                            "forward", trace["report"].copy(), None)
        if (not pending or pending[0] != prior or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not raw or len(raw) > 1200
                or raw.endswith("?") or _QUOTED.search(raw) or len(clauses(raw)) != 1
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        body = clean(self._recognition_text(raw))
        _, stage, report, first = pending
        result = None
        if stage == "forward" and _FORWARD.fullmatch(body):
            line = "As before, then. Now the return step is the interesting one."
            self._result = ((self.visitor, len(self.history), (raw, line)), "return", report, raw)
        elif stage == "return":
            for pattern, outcome, line in _RETURN:
                if pattern.fullmatch(body):
                    result = outcome
                    break
            else:
                return reply, trace
        else:
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="reflection_retrial_result", superseded_route="repair",
                     covered=[0], unhandled=[], retrieved=["control:position"],
                     experimental_control="position", stage="retrial_report_" + stage,
                     report=report, cause_confirmed=False, trial_completed=False,
                     outcome_source="visitor_report", retrial_forward_report=first or raw,
                     retrial_return_report=raw if result else None, retrial_return_outcome=result,
                     retrial_report_complete=result is not None,
                     independently_verified=False)
        return line, trace
