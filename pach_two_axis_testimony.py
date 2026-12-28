"""Preserve consecutive reported source relation and dispute basis separately."""
import re
from pach_observation_dispute import ObservationDisputeVisit, dispute
from pach_source_dependence import relationship
from pach_opinions500 import BANK

TWO_AXIS_TESTIMONY="hybrid-integrated-two-axis-testimony-offline"
_VERIFY=re.compile(r"Have you established which account is correct\?",re.I)
_REL={
 "reported_dependent":"If the accounts derive from one source, their number proves nothing.",
 "reported_separate":"If the observations were independent, compare their circumstances.",
 "reported_unknown":"Their independence is still a question, not a premise.",
}
_BASIS={
 "reported_interpretation":"Compare the explanations against the recorded observation.",
 "reported_observation":"First establish what was actually observed.",
 "reported_unknown":"Separate the observations from the explanations before judging either.",
}
def paired(relation, basis):
    return _REL[relation]+" "+_BASIS[basis]

class TwoAxisTestimonyVisit(ObservationDisputeVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._two_axis=None

    def turn(self,text):
        raw=text.strip();previous=self._question_binding()
        rel,dis=self._relation,self._dispute
        pending,self._two_axis=self._two_axis,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        verification=False
        if rel and rel[0]==previous and self._comparison_ok(rel[1]) and self._valid(previous):
            first,choice,r=rel
            if relationship(first[2][0])!=(r,first[2][1]) or first[1]!=choice[0][1]+1:return reply,trace
            selected=dispute(raw)
            if selected is None:return reply,trace
            b=selected[0];order="relation_first"
        elif dis and dis[0]==previous and self._comparison_ok(dis[1]) and self._valid(previous):
            first,choice,b=dis
            if dispute(first[2][0])!=(b,first[2][1]) or first[1]!=choice[0][1]+1:return reply,trace
            selected=relationship(raw)
            if selected is None:return reply,trace
            r=selected[0];order="basis_first"
        elif pending and pending[0]==previous and self._valid(previous) and _VERIFY.fullmatch(raw):
            last,first,choice,r,b,order=pending
            if not self._comparison_ok(choice) or not self._valid(first) or first[1]!=choice[0][1]+1 or last[1]!=first[1]+1:return reply,trace
            lhs,rhs=(relationship,dispute) if order=="relation_first" else (dispute,relationship)
            a,z=lhs(first[2][0]),rhs(last[2][0])
            if not a or not z or a[0]!=(r if order=="relation_first" else b) or a[1]!=first[2][1] or z[0]!=(b if order=="relation_first" else r) or last[2][1]!=paired(r,b):return reply,trace
            line="No. We have two distinctions to guide an inquiry, not an established result."
            self.history[-1]=(raw,line);mode="two_axis_verification";verification=True
        else:return reply,trace
        if not verification:
            line=paired(r,b);self.history[-1]=(raw,line)
            last=self._question_binding();self._two_axis=(last,first,choice,r,b,order);mode="two_axis_testimony"
        comparison,record=choice
        second,origin,statement,second_kind=record
        original,_,topic,first_kind=origin[4][1]
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
            comparison_turn=comparison[1],first_report_turn=original[1],competing_report_turn=second[1],
            relation_turn=first[1] if order=="relation_first" else last[1],basis_turn=last[1] if order=="relation_first" else first[1],
            source_relation=r,dispute_basis=b,sequence=order,claim_source="visitor_statement",
            independence_verified=False,verified_fact=False,evidence_received=False,opinion_changed=False,world_state_changed=False,
            commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
