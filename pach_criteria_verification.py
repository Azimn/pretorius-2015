"""Allow the two independent followups in either order, once per inquiry."""
from pach_reopened_testimony import ReopenedTestimonyVisit,_REL_CRITERION
from pach_two_axis_testimony import _VERIFY
from pach_evidence_threshold import threshold_reply
from pach_opinions500 import BANK

CRITERIA_VERIFICATION="hybrid-integrated-criteria-verification-offline"

class CriteriaVerificationVisit(ReopenedTestimonyVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._criteria_then_status=None

    def _valid_criteria(self,slot):
        threshold,reopened=slot
        receipt,pending,verification=reopened
        if verification is not None or not self._valid_reopened(reopened):
            return False
        if not self._valid(threshold) or threshold[1]!=receipt[1]+1:
            return False
        _,topic_slot,r,b,_,_=pending
        kind="reported_finding" if b=="reported_interpretation" else "unresolved_inspection"
        selected=threshold_reply(threshold[2][0],topic_slot[2],kind)
        return bool(selected and threshold[2][1]==_REL_CRITERION[r]+" "+selected[1])

    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        slot,self._criteria_then_status=self._criteria_then_status,None
        reopened=self._reopened_testimony
        reply,trace=super().turn(text)
        if trace.get("route")=="reopened_testimony_threshold" and reopened and reopened[2] is None:
            saved=(self._question_binding(),reopened)
            if self._valid_criteria(saved):self._criteria_then_status=saved
            return reply,trace
        if not(slot and prior==slot[0] and self._valid_criteria(slot) and
               trace.get("route")=="repair" and trace.get("calls")==0 and
               self.history[-1]==(raw,reply) and _VERIFY.fullmatch(raw)):
            return reply,trace
        threshold,(receipt,pending,_)=slot
        _,topic_slot,r,b,_,_=pending;topic=topic_slot[2]
        line="No. I have told you what I should require, not what I have established."
        self.history[-1]=(raw,line);self._missed_answer=None
        mode="criteria_then_verification"
        trace.update(route=mode,superseded_route="repair",topic=topic,
          retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
          reentry_turn=receipt[1],criteria_turn=threshold[1],
          source_relation=r,dispute_basis=b,claim_source="visitor_statement",
          verified_fact=False,evidence_received=False,independence_verified=False,
          opinion_changed=False,world_state_changed=False,commitment_created=False,
          question_resolved=False,assent_inferred=False,test_performed=False)
        return line,trace
