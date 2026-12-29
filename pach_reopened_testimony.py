"""Continue an explicitly reopened testimony inquiry, with no evidential upgrade."""
from pach_testimony_reentry import TestimonyReentryVisit,return_topic,_REL,_BASIS
from pach_two_axis_testimony import _VERIFY
from pach_evidence_threshold import threshold_reply
from pach_opinions500 import BANK

REOPENED_TESTIMONY="hybrid-integrated-reopened-testimony-offline"
_NO="No. Returning to a question is not the same as answering it. We have testimony to examine, not a finding."
_REL_CRITERION={
 "reported_dependent":"I should want an observation not derived from the same account.",
 "reported_separate":"First ascertain that the observers really worked independently.",
 "reported_unknown":"First discover whether the accounts have a common origin.",
}

class ReopenedTestimonyVisit(TestimonyReentryVisit):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self._reopened_testimony=None

    def _valid_reopened(self,record):
        receipt,pending,verification=record
        close,slot,r,b,chain,gaps=pending
        topic=slot[2]
        if not(self._valid(receipt) and self._valid(close) and
               all(self._valid(x) for x in chain+gaps) and
               self._release_chain(slot,close)==(r,b,chain) and
               receipt[1]==close[1]+len(gaps)+1 and self._return_topic(receipt[2][0])==topic and
               receipt[2][1]=="Very well, let us return to those accounts. "+_REL[r]+" "+_BASIS[b]+" Neither account has been established."):
            return False
        return verification is None or (
            self._valid(verification) and verification[1]==receipt[1]+1 and
            _VERIFY.fullmatch(verification[2][0]) and verification[2][1]==_NO)

    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        reopened,self._reopened_testimony=self._reopened_testimony,None
        suspended=self._suspended_testimony
        reply,trace=super().turn(text)
        if trace.get("route")=="testimony_reentry" and suspended:
            record=(self._question_binding(),suspended,None)
            if self._valid_reopened(record):self._reopened_testimony=record
            return reply,trace
        if not(reopened and self._valid_reopened(reopened) and
               prior==(reopened[2] or reopened[0]) and trace.get("route")=="repair" and
               trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        receipt,pending,verification=reopened
        _,slot,r,b,_,_=pending;topic=slot[2]
        if verification is None and _VERIFY.fullmatch(raw):
            mode="reopened_testimony_verification";line=_NO
            self.history[-1]=(raw,line)
            self._reopened_testimony=(receipt,pending,self._question_binding())
        else:
            kind="reported_finding" if b=="reported_interpretation" else "unresolved_inspection"
            selected=threshold_reply(raw,topic,kind)
            if selected is None:return reply,trace
            mode="reopened_testimony_threshold"
            # Domain-specific resource already reviewed in earlier donor work.
            # Source relation remains reported; this is a hypothetical criterion.
            line=_REL_CRITERION[r]+" "+selected[1]
            self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,
          retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
          reentry_turn=receipt[1],verification_turn=verification[1] if verification else None,
          source_relation=r,dispute_basis=b,claim_source="visitor_statement",
          verified_fact=False,evidence_received=False,independence_verified=False,
          opinion_changed=False,world_state_changed=False,commitment_created=False,
          question_resolved=False,assent_inferred=False,test_performed=False)
        return line,trace
