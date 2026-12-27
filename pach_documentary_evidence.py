"""Visit-local documentary testimony, separate from observation and verification."""
from dataclasses import dataclass,replace
import re
from pach_observation import Report,direct_report,fields,_QUOTED
from pach_scientific_attribution import ScientificAttributionVisit
DOCUMENTARY_EVIDENCE="hybrid-integrated-documentary-evidence-offline"
_DOC=re.compile(r"(my notebook|my journal|the laboratory register) (?:records|states)(?: that)? (.+)\.",re.I)
@dataclass(frozen=True)
class DocumentaryEvidence:
    visitor: Report
    entry: Report
    document: str
    basis: str="unknown"

def begin(prior,raw):
    m=_DOC.fullmatch(raw)
    if not m:return None
    s=direct_report(m[2])
    if not s or s["retract"] or not s["object"]:return None
    report=fields(s,s["object"].casefold())
    if (report.subject,report.event)!=(prior.subject,prior.event):return None
    state=DocumentaryEvidence(prior,report,m[1].casefold())
    line=("One account leaves the conditions unspecified. Is the entry a copy of yours or the record of another trial?"
          if (prior.condition is None)!=(report.condition is None) else
          "The circumstances in that entry are not the same. Is it a record of your observation, or of another trial?"
          if prior.condition!=report.condition else
          "The entry contradicts your account. Is it a copy of what you told me, or a record of another trial?"
          if prior.positive!=report.positive else
          "A record is useful, certainly. Is that entry a copy of your account, or the record of another trial?")
    return state,"document_report",line

def follow(state,raw):
    q=raw.casefold()
    if q in ("it is a copy of my account.","actually, it is a copy of my account."):
        return replace(state,basis="reported_copy"),"document_basis",(
            "Then we had better compare your words with the entry. It is no second observation."
            if state.visitor.positive!=state.entry.positive or state.visitor.condition!=state.entry.condition else
            "Then it is one account in two forms, not two observations. Do keep the distinction.")
    if q=="it records an earlier trial.":
        return replace(state,basis="reported_earlier_trial"),"document_basis",(
            "Then the circumstances matter particularly. An earlier trial is not a repetition under identical conditions."
            if state.visitor.condition!=state.entry.condition else
            "That gives us a reported earlier trial. I should want the date and the circumstances before comparing the results.")
    if q=="i do not know who wrote it.":
        return replace(state,basis="unknown"),"document_uncertain","Then the authorship remains open. I cannot treat a line in a book as a verified observation."
    if q=="does that prove it?":
        line=("Hardly. One account leaves the circumstances unspecified." if (state.visitor.condition is None)!=(state.entry.condition is None) else
              "Hardly. Your account and the entry describe different circumstances." if state.visitor.condition!=state.entry.condition else
              "No. The entry and your account disagree." if state.visitor.positive!=state.entry.positive else
              "Not proof. A reported earlier trial is worth examining, but I have not examined it." if state.basis=="reported_earlier_trial" else
              "Hardly. The entry has not established a second observation.")
        return state,"document_judgment",line
    if q=="what would you try next?":
        line=("Compare the dated entries and their conditions before repeating anything." if state.basis=="reported_earlier_trial" else
              "Compare the original wording against your account before considering a fresh trial." if state.basis=="reported_copy" else
              "Determine who made the entry and what was actually observed.")
        return state,"document_inquiry",line
    return None

class DocumentaryEvidenceVisit(ScientificAttributionVisit):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self._document=None
    def turn(self,text):
        raw=text.strip();binding=self._question_binding();prior=self.observations
        bound,self._document=self._document,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=None
        if bound and bound[0]==binding:result=follow(bound[1],raw)
        elif prior and len(prior.reports)==1 and prior.trials is None and binding[2] and len(self.history)>=2:
            if self.history[-2]==binding[2] and direct_report(binding[2][0]):result=begin(prior.reports[0],raw)
        if result is None:return reply,trace
        state,stage,line=result
        self.history[-1]=(raw,line);self._document=(self._question_binding(),state)
        trace.update(route="documentary_evidence",superseded_route="repair",retrieved=["documentary_evidence:"+stage],covered=[0],unhandled=[],answer_kind=stage,answer_source="visitor_statement",subject=state.visitor.subject,event=state.visitor.event,visitor_positive=state.visitor.positive,entry_positive=state.entry.positive,visitor_condition=state.visitor.condition,entry_condition=state.entry.condition,document_source=state.document,reported_basis=state.basis,verified_fact=False,document_inspected=False,observation_count_verified=False)
        return line,trace
