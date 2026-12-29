"""Bounded natural requests for an already delivered opinion's reason.

The existing reason receipt, one-use budget and downstream challenge machinery
remain authoritative. This opt-in adds ordinary formulations, not new motives.
"""
import re
from pach_return_phrasing import ReturnPhrasingVisit
from pach_opinion_reason import REASONS
from pach_habits import clauses
from pach_observation import _QUOTED

ORDINARY_REASON="hybrid-integrated-ordinary-reason-offline"
_QUESTION=re.compile(r"(?:what(?:'s| is) the reason for that opinion|"
                     r"(?:would|could) you say a little more about your reasons|"
                     r"(?:could|would) you explain the reasoning behind that)\?",re.I)
_DECLARATION=re.compile(r"(?:i(?:'m| am) curious how you came to that conclusion|"
                        r"i (?:don't|do not) quite follow your reasoning)\.",re.I)
def asks_reason(raw):
    raw=raw.replace("’","'")
    return (len(clauses(raw))==1 and not _QUOTED.search(raw)
            and bool(_QUESTION.fullmatch(raw) or _DECLARATION.fullmatch(raw)))

class OrdinaryReasonVisit(ReturnPhrasingVisit):
    def _reason_for(self,raw,topic,used):
        original=super()._reason_for(raw,topic,used)
        if original is not None:return original
        if topic in REASONS and "why" not in used and asks_reason(raw):
            return REASONS[topic]
        return None
