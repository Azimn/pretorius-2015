"""Reported evidence has a source and a basis, not a second observed event.
Independence, content and authority are separate; no world-memory writes.
"""
from dataclasses import dataclass, replace
import re
# Adapted from the isolated experiment at 05d89fe2b2161162ec4e3bb36ce6be99372bb72c.
from pach_observation import Report, direct_report, fields

_SOURCE=re.compile(r"(my assistant|the laboratory assistant) (?:says|reports)(?: that)? (.+)\.",re.I)
@dataclass(frozen=True)
class ScientificEvidence:
    prior: Report
    reported: Report
    source: str
    basis: str = "unknown"

def begin(prior,raw):
    if prior.condition is not None:return None
    m=_SOURCE.fullmatch(raw)
    if not m:return None
    statement=direct_report(m[2])
    if not statement or statement["retract"] or not statement["object"]:return None
    report=fields(statement,statement["object"].casefold())
    if (report.subject,report.event,report.condition)!=(prior.subject,prior.event,prior.condition):return None
    state=ScientificEvidence(prior,report,m[1].casefold())
    line=("An awkward disagreement. Did your assistant observe it, or is this your own account at second hand?"
          if prior.positive!=report.positive else
          "Very interesting. Did your assistant witness it, or merely hear of it from you?")
    return state,"source_report",line

def follow(state,raw):
    q = raw.casefold().rstrip(".!?")
    q = re.sub(r"^(?:actually,? )?(?:he|she|they|my assistant|the laboratory assistant) ", "he ", q)
    q = re.sub(r" (?:herself|themselves|themself)$", " himself", q)
    q = q.replace("he were repeating", "he was repeating")
    q = re.sub(r"whether (?:she|they) saw it$", "whether he saw it", q)
    q += "?" if q in ("does that prove it", "what would you try next") else "."
    if q in ("he was repeating my account.","actually, he was repeating my account."):
        return replace(state,basis="reported_derivative"),"source_basis",(
            "Then the accounts differ somewhere in the telling. That is a matter for the notebook, not a second experiment."
            if state.prior.positive!=state.reported.positive else
            "Then we have one reported observation and two voices. I should not count them twice.")
    if q in ("he made a separate observation.","he observed it himself."):
        return replace(state,basis="reported_separate"),"source_basis",(
            "Two accounts in disagreement. I should be very particular about the conditions of each."
            if state.prior.positive!=state.reported.positive else
            "Rather more interesting. That observation may support yours, if the circumstances were comparable.")
    if q=="i do not know whether he saw it.":
        return replace(state,basis="unknown"),"source_uncertain","Then leave that question open. A second telling is not necessarily a second observation."
    if q=="does that prove it?":
        line=("It proves nothing of the sort. First reconcile the two accounts." if state.prior.positive!=state.reported.positive else
              "Encouraging, certainly. Proof would require rather more than two reported observations." if state.basis=="reported_separate" else
              "Hardly. We have no established second observation.")
        return state,"evidence_judgment",line
    if q=="what would you try next?":
        line=("Compare the two original entries, particularly the circumstances of each observation." if state.basis=="reported_separate" else
              "Ask for a separate observation rather than another telling of yours." if state.basis=="reported_derivative" else
              "Ask your assistant to describe precisely what was seen.")
        return state,"next_inquiry",line
    return None
