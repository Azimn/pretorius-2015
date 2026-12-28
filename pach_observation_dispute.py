"""Actor-local distinction between reported observation and interpretation."""
import re
from pach_source_dependence import SourceDependenceVisit
from pach_opinions500 import BANK

OBSERVATION_DISPUTE="hybrid-integrated-observation-dispute-offline"
_PATTERNS=(
 ("reported_interpretation",r"(?:They observed the same thing but interpreted it differently|The accounts disagree about the interpretation, not the observation)\.", "Then the observation itself may be innocent of this quarrel. Let us put the observed result beside the two explanations, and see what each explanation predicts."),
 ("reported_observation",r"(?:The witnesses disagree about what they actually saw|The observations themselves differ)\.", "Then I should examine the conditions of the observations before arguing about their meaning. Two incompatible readings call for a repeated experiment."),
 ("reported_unknown",r"(?:I cannot tell whether the disagreement concerns observation or interpretation|It is unclear whether they saw different things or drew different conclusions)\.", "Then separate what each witness says occurred from what each makes of it. We cannot yet say where the disagreement lies."),
)
_VERIFY=re.compile(r"Have you established which account is correct\?",re.I)

def dispute(raw):
    for kind,pattern,line in _PATTERNS:
        if re.fullmatch(pattern,raw,re.I):return kind,line
    return None

class ObservationDisputeVisit(SourceDependenceVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._dispute=None
    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        choice=self._competing_choice
        pending,self._dispute=self._dispute,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        if choice and choice[0]==prior and self._comparison_ok(choice):
            selected=dispute(raw)
            if not selected:return reply,trace
            kind,line=selected;mode="dispute_basis"
            self.history[-1]=(raw,line)
            receipt=self._question_binding()
            self._dispute=(receipt,choice,kind)
        elif pending and pending[0]==prior and self._valid(prior) and self._comparison_ok(pending[1]) and _VERIFY.fullmatch(raw):
            receipt,choice,kind=pending
            if dispute(receipt[2][0])!=(kind,receipt[2][1]) or receipt[1]!=choice[0][1]+1:return reply,trace
            mode="dispute_basis_verification"
            line="Not yet. Your distinction tells me what to investigate, not which witness is right."
            self.history[-1]=(raw,line)
        else:return reply,trace
        comparison,record=choice
        second,origin,statement,second_kind=record
        first,_,topic,first_kind=origin[4][1]
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
                     first_report_turn=first[1],competing_report_turn=second[1],
                     comparison_turn=comparison[1],basis_turn=receipt[1],dispute_basis=kind,
                     basis_statement=receipt[2][0],claim_source="visitor_statement",
                     independence_verified=False,verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
