"""An explicitly bounded, non-assenting continuation after reopening."""
import re
from pach_reopened_reassessment import ReopenedReassessmentVisit
from pach_conditional_revision import revision_reply
from pach_inspection_followup import inspection_result
from pach_opinions500 import BANK

REOPENED_ACK="hybrid-integrated-reopened-ack-offline"
_ACK=re.compile(r"I (?:see|understand)\.",re.I)

def acknowledgment(kind):
    if kind in ("unresolved_inspection","incomplete_document"):
        return "Then for the moment we have a question, not an answer."
    return "The distinction is worth keeping. An account of an observation is not the observation itself."

class ReopenedAckVisit(ReopenedReassessmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._ack_bridge=None

    def _check_report(self,pending):
        receipt,(question,closed),topic,kind=pending
        selected=inspection_result(receipt[2][0],topic)
        return (self._valid(receipt) and self._valid(question) and self._valid_closure(closed)
                and question[1]+1==receipt[1] and topic==closed[1]
                and selected is not None and selected[0]==kind)

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending=self._reassessment
        bridge,self._ack_bridge=self._ack_bridge,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        if pending and pending[0]==prior and _ACK.fullmatch(raw) and self._check_report(pending):
            receipt,(question,closed),topic,kind=pending
            line=acknowledgment(kind)
            self.history[-1]=(raw,line)
            self._missed_answer=None
            self._ack_bridge=(self._question_binding(),pending)
            mode="acknowledgment"
        elif bridge and bridge[0]==prior and self._check_report(bridge[1]):
            ack,(receipt,(question,closed),topic,kind)=bridge
            if not (self._valid(ack) and receipt[1]+1==ack[1]
                    and _ACK.fullmatch(ack[2][0]) and ack[2][1]==acknowledgment(kind)):
                return reply,trace
            selected=revision_reply(raw,topic,kind)
            if not selected or selected[0] not in ("conditional_reassessment","revision_reserved"):
                return reply,trace
            mode,line=selected
            self.history[-1]=(raw,line)
            self._missed_answer=None
        else:return reply,trace
        trace.update(route="reopened_ack",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":reopened_ack:"+mode],covered=[0],unhandled=[],
                     ack_kind=mode,report_turn=receipt[1],reopened_question_turn=question[1],
                     closure_turn=closed[0][1],finding_kind=kind,finding_statement=receipt[2][0],
                     claim_source="visitor_statement",verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,
                     assent_inferred=False,question_resolved=False)
        return line,trace
