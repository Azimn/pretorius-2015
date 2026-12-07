"""An hourly dialogue packet becomes a scoped, optional offline behavior."""
import re
from time import perf_counter

from pach_evidence_return import EvidenceReturnVisit
from pach_habits import clauses
from pach_observation import _QUOTED, clean

ERRAND_RECONSIDER = "hybrid-integrated-errand-reconsider-offline"

_REQUEST = re.compile(
    r"(?:could|would|can) you (?:please )?(?:fetch|bring) (?:me )?(?:my|the) "
    r"(?P<object>coat|umbrella)(?:,? please)?", re.I
)
_REASON = re.compile(
    r"(?:my ankle (?:is injured|is sprained|will not bear my weight)|"
    r"i (?:twisted|sprained|hurt) my ankle(?: on the step(?:s)?)?)", re.I
)


class ErrandReconsiderMixin:
    """Reconsider a real refusal without executing or promising an action."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._refused_room_item = None

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw) > 1200:
            return super().turn(text)
        item, self._refused_room_item = self._refused_room_item, None
        parts = clauses(raw)
        solo = len(parts) == 1 and not _QUOTED.search(raw)
        body = clean(parts[0]) if solo else ""
        if (item and self.dispute == "independence" and solo and not raw.endswith("?")
                and _REASON.fullmatch(body)):
            self.dispute = None
            self.countered = 0
            self.friction = max(0, self.friction - 1)
            reply, trace = self._speak(
                raw, f"That's different. Where did you leave the {item}?",
                "reconsider", "independence", perf_counter(), (0,),
            )
            trace.update(reconsidered_item=item, willingness="conditional",
                         action_executed=False)
            return reply, trace
        speech, trace = super().turn(text)
        match = _REQUEST.fullmatch(body)
        if (match and self.dispute == "independence" and (
                (trace.get("route") == "individual"
                 and trace.get("retrieved") == ["stance:independence:errand"])
                or (trace.get("route") == "identity_boundary"
                    and trace.get("boundary_family") == "errand"
                    and trace.get("retrieved") == ["boundary:polite_service"]))):
            self._refused_room_item = match["object"].lower()
        return speech, trace


class ErrandReconsiderVisit(ErrandReconsiderMixin, EvidenceReturnVisit):
    """Opt-in mode for the authored coat exchange and analogous room requests."""
