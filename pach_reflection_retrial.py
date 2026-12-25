"""Opt-in local rejoinders to an actually delivered suggestion to repeat."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_reflection_objection import ReflectionObjectionVisit

REFLECTION_RETRIAL = "hybrid-integrated-reflection-retrial-offline"
_RULES = (
    (False, r"(?:i(?:'ll| will) repeat the trial|very well,? i(?:'ll| will) try it again)",
     "accept", "Excellent. The very same two places, if you please. There is no virtue in changing the experiment before we have repeated it."),
    (True, r"shall i try it again", "permission",
     "By all means. Go from the first position to the second and back again, without changing anything else."),
    (True, r"what should i do differently", "method",
     "Differently? Nothing at all. It is the first experiment I want repeated, not a fresh arrangement."),
    (False, r"i (?:don['’]t want to|won['’]t) repeat the trial", "decline",
     "As you wish. But I shall reserve my opinion of the light until we have something better than a single trial."),
)


class ReflectionRetrialVisit(ReflectionObjectionVisit):
    """Consume one adjacent reply to the doctor's own repeat proposal."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._retrial = None

    def turn(self, text):
        pending, self._retrial = self._retrial, None
        raw = text.strip()
        prior = (self.visitor, len(self.history), self.history[-1] if self.history else None)
        reply, trace = super().turn(text)
        if (trace.get("route") == "reflection_objection"
                and trace.get("return_outcome") == "stayed"
                and not trace.get("cause_confirmed")
                and reply.endswith("I'd repeat the trial.")
                and self.history[-1] == (raw, reply)):
            self._retrial = ((self.visitor, len(self.history), self.history[-1]),
                             trace["report"].copy())
        if (not pending or pending[0] != prior or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not raw or len(raw) > 1200
                or _QUOTED.search(raw) or len(clauses(raw)) != 1
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        body = clean(self._recognition_text(raw))
        for question, pattern, intent, line in _RULES:
            if raw.endswith("?") == question and re.fullmatch(pattern, body, re.I):
                self.history[-1] = (raw, line)
                trace.update(route="reflection_retrial", superseded_route="repair",
                             covered=[0], unhandled=[], retrieved=["control:position"],
                             experimental_control="position", stage="retrial_" + intent,
                             report=pending[1], cause_confirmed=False, trial_completed=False)
                return line, trace
        return reply, trace
