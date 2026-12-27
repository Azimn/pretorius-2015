"""Opt-in uptake of an adjacent first-person report of one knock."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_ordinary_proposal import VocativeVisit

KNOCK_REPORT = "hybrid-integrated-knock-report-offline"
_ONE_KNOCK = re.compile(
    r"i heard (?P<detail>a (?:(?:faint|sharp|dull|single) )?knock)"
    r"(?: (?:in the (?:passage|hall|stairwell|workroom|vestry)"
    r"|from the (?:passage|hall|cellar|wall|stairwell)|on the door|outside))?",
    re.I,
)


class KnockReportVisit(VocativeVisit):
    """Reuse the existing observation/conjecture guards and source trace."""

    report_rules = VocativeVisit.report_rules + (("sound", _ONE_KNOCK),)


KNOCK_NEGATIVE = "hybrid-integrated-knock-negative-offline"
_NO_SECOND_KNOCK = re.compile(
    r"(?:there (?:was no second|wasn't another|wasn't a second|was not another) knock"
    r"(?: after it)?|i (?:only heard|heard only) one knock)", re.I,
)


class KnockNegativeVisit(KnockReportVisit):
    """Take up a negative answer only after an actual carpet-result reply."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._knock_question = None

    def turn(self, text):
        prior, self._knock_question = self._knock_question, None
        control = self._pending_control
        raw = text.strip()
        reply, trace = super().turn(text)
        if (control and control[0] == "carpet"
                and trace.get("route") == "sensory_followthrough"
                and trace.get("stage") == "reported_result"
                and control[1].kind == "sound" and control[1].detail.endswith(" knock")):
            self._knock_question = control
        if (not prior or trace.get("route") != "repair" or trace.get("calls") != 0
                or not raw or len(raw) > 1200 or raw.endswith("?") or _QUOTED.search(raw)
                or len(clauses(raw)) != 1 or not self.history or self.history[-1] != (raw, reply)
                or not _NO_SECOND_KNOCK.fullmatch(clean(self._recognition_text(raw)).replace("’", "'"))):
            return reply, trace
        arm, report = prior
        line = ("No second knock that you could hear, then. You heard it more faintly with the carpet down. "
                "That doesn't tell us what made the first knock.")
        reply, trace = self._record(raw, line, trace, "reported_negative", arm, report)
        trace.update(route="knock_negative", heard_second_knock=False)
        return reply, trace
