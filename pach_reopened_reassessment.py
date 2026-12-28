"""Conditional opinion uptake after a genuinely delivered reopened report."""
from pach_unresolved_return import UnresolvedReturnVisit
from pach_conditional_revision import revision_reply
from pach_inspection_followup import inspection_result
from pach_opinions500 import BANK

REOPENED_REASSESSMENT="hybrid-integrated-reopened-reassessment-offline"

class ReopenedReassessmentVisit(UnresolvedReturnVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._reassessment=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        reopened=self._reopened
        pending,self._reassessment=self._reassessment,None
        reply,trace=super().turn(text)
        if (reopened and reopened[0]==prior and trace.get("route")=="unresolved_return"
                and trace.get("return_kind")=="reopened_report"
                and self._valid_closure(reopened[1])):
            topic=trace["topic"]
            selected=inspection_result(raw,topic)
            if selected and selected[0]==trace["new_finding_kind"]:
                self._reassessment=(self._question_binding(),reopened,topic,selected[0])
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        receipt,(question,closed),topic,kind=pending
        if not (self._valid(receipt) and self._valid(question) and self._valid_closure(closed)
                and question[1]+1==receipt[1] and topic==closed[1]):
            return reply,trace
        report=receipt[2][0]
        selected=inspection_result(report,topic)
        if not selected or selected[0]!=kind:return reply,trace
        response=revision_reply(raw,topic,kind)
        if not response or response[0] not in ("conditional_reassessment","revision_reserved"):
            return reply,trace
        mode,line=response
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="reopened_reassessment",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":reopened_reassessment:"+mode],covered=[0],unhandled=[],
                     revision_kind=mode,basis_reply=receipt[2][1],finding_statement=report,finding_kind=kind,
                     reopened_question_turn=question[1],closure_turn=closed[0][1],
                     claim_source="visitor_statement",verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,
                     assent_inferred=False,question_resolved=False)
        return line,trace
