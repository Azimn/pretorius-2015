"""Prefer a unique explicitly named opinion over an adjacent semantic alias.

Only intervene after the existing bank's authority, boundary and quote
checks, before choosing speech, recording history or allocating followups.
"""
from pach_opinion_request import OpinionRequestVisit, opinion_request

OPINION_PRECEDENCE = "hybrid-integrated-opinion-precedence-offline"

def explicit_precedence(part, parts, match):
    """Retain other routes and compound turns; resolve only a semantic conflict."""
    if len(parts) != 1 or not match or match[1] != "semantic":
        return match
    exact = opinion_request(part)
    if exact is not None and exact != match[0]:
        return exact, "exact"
    return match

class OpinionPrecedenceVisit(OpinionRequestVisit):
    def _lookup_part(self, part, parts):
        return explicit_precedence(part, parts, super()._lookup_part(part, parts))
