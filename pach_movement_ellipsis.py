"""Opt-in uptake of an elliptical result of a pending comparison."""
import re

from pach_knock_report import KnockNegativeVisit

MOVEMENT_ELLIPSIS = "hybrid-integrated-movement-ellipsis-offline"


class MovementEllipsisVisit(KnockNegativeVisit):
    """The position comparison is the only source for these referents."""

    result_rules = {
        **KnockNegativeVisit.result_rules,
        "position": KnockNegativeVisit.result_rules["position"] + ((
            re.compile(r"it (?:moved|shifted) (?:when|as) i did", re.I),
            "It moved when you did. A reflection might do that, but it isn't the only explanation. "
            "Try the same step back before we give it a name.",
        ),),
    }
