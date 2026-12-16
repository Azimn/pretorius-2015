"""Opt-in uptake of an adjacent first-person report of one knock."""
import re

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
