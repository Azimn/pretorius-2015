"""Reported evidence has a source and a basis, not a second observed event.
Independence, content and authority are separate; no world-memory writes.
"""
from dataclasses import dataclass, replace
import re
from pach_notice_servant import NoticeServantVisit
from pach_observation import Report, direct_report, fields, _QUOTED

SCIENTIFIC_ATTRIBUTION="hybrid-integrated-scientific-attribution-offline"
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
    line=("An awkward disagreement. Did your assistant observe it, or is he merely giving me another account of yours?"
          if prior.positive!=report.positive else
          "Very interesting. Did your assistant make an observation of his own, or is he repeating your account?")
    return state,"source_report",line

def follow(state,raw):
    q=raw.casefold()
    if q in ("he was repeating my account.","actually, he was repeating my account."):
        return replace(state,basis="reported_derivative"),"source_basis",(
            "Then the accounts differ somewhere in the telling. That is a matter for the notebook, not a second experiment."
            if state.prior.positive!=state.reported.positive else
            "Then we have one reported observation and two voices. I should not count them twice.")
    if q in ("he made a separate observation.","he observed it himself."):
        return replace(state,basis="reported_separate"),"source_basis",(
            "Two accounts in disagreement. I should be very particular about the conditions of each."
            if state.prior.positive!=state.reported.positive else
            "Rather more interesting. His observation may support yours, if the circumstances were comparable.")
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
              "Ask for an account in his own words and determine whether he actually observed it.")
        return state,"next_inquiry",line
    if q.startswith("no, "):
        statement=direct_report(raw)
        if statement and statement["retract"] and statement["object"]:
            report=fields(statement,statement["object"].casefold())
            if (report.subject,report.event,report.condition)==(state.prior.subject,state.prior.event,state.prior.condition) and report.positive!=state.prior.positive:
                return replace(state,prior=report),"visitor_revision","Very well. That alters your account, not his. I should compare the two before drawing any conclusion."
    return None

class ScientificAttributionVisit(NoticeServantVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._scientific=None
    def turn(self,text):
        raw=text.strip();binding=self._question_binding();prior=self.observations
        bound,self._scientific=self._scientific,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0
               and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=None
        if bound and bound[0]==binding:result=follow(bound[1],raw)
        elif prior and len(prior.reports)==1 and prior.trials is None and binding[2] and len(self.history)>=2:
            # Begin only after the exact immediately delivered observation exchange.
            if self.history[-2]==binding[2] and direct_report(binding[2][0]):
                result=begin(prior.reports[0],raw)
        if result is None:return reply,trace
        state,stage,line=result
        self.history[-1]=(raw,line);self._scientific=(self._question_binding(),state)
        trace.update(route="scientific_attribution",superseded_route="repair",retrieved=["scientific_attribution:"+stage],
                     covered=[0],unhandled=[],answer_kind=stage,answer_source="visitor_statement",
                     subject=state.prior.subject,event=state.prior.event,visitor_positive=state.prior.positive,
                     third_party_positive=state.reported.positive,third_party_source=state.source,
                     reported_basis=state.basis,verified_fact=False,observation_count_verified=False)
        return line,trace
