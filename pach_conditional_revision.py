"""Opinion reconsideration after a delivered inspection response.

The visitor report can affect a provisional assessment, not the durable
opinion. Closing a conversation is not resolving the question.
"""
import re
from types import MappingProxyType
from pach_inspection_followup import InspectionFollowupVisit,inspection_result
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

CONDITIONAL_REVISION="hybrid-integrated-conditional-revision-offline"
_REVISION=MappingProxyType({
 "discovery named for its sponsor":("It might strengthen the claim to have made the observation, not the claim to have made the discovery.","It would weaken that interpretation of the observation, not settle who deserves the credit."),
 "perfectly obedient experiment":("I should grant the instrument a little more credit, if so. I should not excuse the experimenter from scrutiny.","It would strengthen my objection considerably. An apparatus that cannot contradict its master is a poor witness."),
 "apprentice who talks back":("It would make me less inclined to blame the apprentice for the vessel. I should still examine the conduct of the experiment.","It would make an accident during use more plausible, not prove that the apprentice caused it."),
 "discoveries made by amateurs":("It would improve my estimate of the agreement, provided the tests were indeed independent.","It would diminish the value of that agreement. Two readings are not two independent witnesses on that account."),
 "genteel coercion":("It would make the allegation worth examining more closely. Losing one's lodging is no mere social inconvenience.","It would remove that particular ground for suspicion. I should not infer that the refusal was free of other consequences."),
 "tall tower as a place to work":("It would recommend the hoist on that particular journey. A single safe ascent is hardly a guarantee.","It would tell distinctly against the arrangement. I should want to know whether the damage was peculiar to that journey."),
})
_ASK=re.compile(r"(?:does that alter your opinion|would that change your view)\?",re.I)
_CLOSE=re.compile(r"(?:then i shall leave the question open|let us leave the matter unresolved)",re.I)

def revision_reply(raw,topic,kind):
    if topic not in _REVISION or not isinstance(raw,str) or len(raw)>160:return None
    if _ASK.fullmatch(raw.strip()):
        if kind in ("unresolved_inspection","incomplete_document"):
            return "revision_reserved","I have no conclusion to revise on that evidence. The question is precisely what we have not yet established."
        if kind in ("reported_finding","reported_document_finding","reported_counterfinding"):
            return "conditional_reassessment",_REVISION[topic][kind=="reported_counterfinding"]+" I should reserve final judgment until the report is substantiated."
    if single_statement(raw) and _CLOSE.fullmatch(clean(raw)):
        return "unresolved_closure","Very well. Leave it open, not settled. We may return to it when there is something better than an account of the evidence."
    return None

class ConditionalRevisionVisit(InspectionFollowupVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._revision_pending=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._revision_pending=self._revision_pending,None
        reply,trace=super().turn(text)
        if trace.get("route")=="inspection_followup":
            result=inspection_result(raw,trace.get("topic"))
            if result==(trace["finding_kind"],reply):
                self._revision_pending=(self._question_binding(),trace["topic"],trace["finding_kind"],raw)
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,topic,kind,report=pending
        selected=revision_reply(raw,topic,kind)
        if selected is None:return reply,trace
        mode,line=selected
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="conditional_revision",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":conditional_revision:"+mode],covered=[0],unhandled=[],
                     basis_reply=prior[2][1],finding_statement=report,finding_kind=kind,
                     revision_kind=mode,claim_source="visitor_statement",verified_fact=False,
                     evidence_received=False,opinion_changed=False,world_state_changed=False,
                     commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
