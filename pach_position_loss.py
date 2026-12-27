"""Opt-in uptake of an angle-dependent disappearance reported by the visitor."""
import re

from pach_movement_ellipsis import MovementEllipsisVisit

POSITION_LOSS = "hybrid-integrated-position-loss-offline"


class PositionLossVisit(MovementEllipsisVisit):
    """Only the active position comparison licenses this result."""

    result_rules = {
        **MovementEllipsisVisit.result_rules,
        "position": MovementEllipsisVisit.result_rules["position"] + ((
            re.compile(
                r"it (?:vanished|disappeared|went out of sight) (?:when|as) i "
                r"(?:stepped sideways|moved sideways|changed my angle)", re.I
            ),
            "Gone when you changed your position. Interesting. A reflection would account for that, "
            "but so would an obstruction. We have not discovered the source of the light.",
        ),),
    }
