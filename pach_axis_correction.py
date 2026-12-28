"""One-use correction of a delivered two-axis testimony, not a fact update."""
import re
from pach_two_axis_testimony import TwoAxisTestimonyVisit, paired, _REL, _BASIS, _VERIFY
from pach_source_dependence import relationship
from pach_observation_dispute import dispute
from pach_opinions500 import BANK

AXIS_CORRECTION="hybrid-integrated-axis-correction-offline"
_PREFIX=re.compile(r"(?:Actually, |Correction: )(.+)",re.I)

def parse_correction(raw):
    match=_PREFIX.fullmatch(raw)
    if not match:return None
    for axis,parse in (("relation",relationship),("basis",dispute)):
        found=parse(match[1])
        if found:return axis,found[0]
    return None

class AxisCorrectionVisit(TwoAxisTestimonyVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._axis_revision=None

    def _valid_pair(self,pending):
        last,first,choice,r,b,order=pending
        if not (self._comparison_ok(choice) and self._valid(first) and self._valid(last)
                and first[1]==choice[0][1]+1 and last[1]==first[1]+1):return False
        lhs,rhs=(relationship,dispute) if order=="relation_first" else (dispute,relationship)
        a,z=lhs(first[2][0]),rhs(last[2][0])
        return bool(a and z and a[0]==(r if order=="relation_first" else b)
                    and a[1]==first[2][1] and z[0]==(b if order=="relation_first" else r)
                    and last[2][1]==paired(r,b))

    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        pair=self._two_axis
        revision,self._axis_revision=self._axis_revision,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):return reply,trace
        if pair and pair[0]==prior and self._valid_pair(pair):
            selected=parse_correction(raw)
            if not selected:return reply,trace
            axis,value=selected
            _,_,choice,old_r,old_b,order=pair
            r,b=(value,old_b) if axis=="relation" else (old_r,value)
            line="Very well, let us amend that distinction. "+paired(r,b)
            self.history[-1]=(raw,line)
            self._axis_revision=(self._question_binding(),pair,axis,r,b)
            mode="axis_correction"
        elif revision and revision[0]==prior and self._valid(prior) and _VERIFY.fullmatch(raw):
            receipt,pair,axis,r,b=revision
            if not self._valid_pair(pair) or receipt[1]!=pair[0][1]+1:return reply,trace
            if parse_correction(receipt[2][0])!=(axis,r if axis=="relation" else b):return reply,trace
            if receipt[2][1]!="Very well, let us amend that distinction. "+paired(r,b):return reply,trace
            _,_,choice,old_r,old_b,order=pair
            line="No. Your correction alters the inquiry, not the evidence in our hands."
            self.history[-1]=(raw,line);mode="axis_correction_verification"
        else:return reply,trace
        comparison,record=choice
        second,origin,_,_=record
        original,_,topic,_=origin[4][1]
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
            comparison_turn=comparison[1],first_report_turn=original[1],competing_report_turn=second[1],
            prior_relation=old_r,prior_basis=old_b,corrected_axis=axis,source_relation=r,dispute_basis=b,
            claim_source="visitor_statement",independence_verified=False,verified_fact=False,evidence_received=False,
            opinion_changed=False,world_state_changed=False,commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
