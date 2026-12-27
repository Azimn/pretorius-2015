"""Opt-in evidence-bound objection to the reflection conjecture."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_position_return import PositionReturnVisit

REFLECTION_OBJECTION = "hybrid-integrated-reflection-objection-offline"

_OBJECTION = re.compile(
    r"(?:then it cannot have been a reflection|"
    r"that doesn['’]t sound like a reflection to me|"
    r"then i was wrong about the reflection)", re.I)
_QUESTION = re.compile(r"does that rule out a reflection", re.I)

_LINES = {
    "stayed": "Not so fast. It failed to follow you back, which spoils that neat little explanation. It doesn't settle what the light was. I'd repeat the trial.",
    "returned": "On the contrary, it followed you in both directions. That is quite compatible with a reflection, but it isn't proof of one.",
}


class ReflectionObjectionVisit(PositionReturnVisit):
    """An actual delivered return report licenses one adjacent rejoinder."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._objection = None

    def turn(self, text):
        pending, self._objection = self._objection, None
        raw = text.strip()
        prior = (self.visitor, len(self.history), self.history[-1] if self.history else None)
        reply, trace = super().turn(text)
        if (trace.get("route") == "position_return" and trace.get("return_outcome") in _LINES
                and not trace.get("cause_confirmed") and self.history[-1] == (raw, reply)):
            self._objection = ((self.visitor, len(self.history), self.history[-1]),
                               trace["return_outcome"], trace["report"].copy())
        if (not pending or pending[0] != prior or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not raw or len(raw) > 1200
                or _QUOTED.search(raw) or len(clauses(raw)) != 1
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        body = clean(self._recognition_text(raw))
        rule = _QUESTION if raw.endswith("?") else _OBJECTION
        if not rule.fullmatch(body):
            return reply, trace
        _, outcome, report = pending
        line = _LINES[outcome]
        self.history[-1] = (raw, line)
        trace.update(route="reflection_objection", superseded_route="repair",
                     covered=[0], unhandled=[], retrieved=["control:position"],
                     experimental_control="position", stage="hypothesis_objection",
                     return_outcome=outcome, report=report, cause_confirmed=False)
        return line, trace
