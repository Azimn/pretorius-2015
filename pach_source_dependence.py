"""One-use, actor-local custody of reported source relationships."""
import re
from pach_competing_reports import CompetingReportsVisit, _CHOICE
from pach_opinions500 import BANK

SOURCE_DEPENDENCE="hybrid-integrated-source-dependence-offline"
_PATTERNS=(
 ("reported_dependent",r"(?:The second account was copied from the first|Both accounts came from the same notebook)\.", "Then we may have two versions of a single observation. A copy has no right to the dignity of a second experiment."),
 ("reported_separate",r"(?:The witnesses made separate observations|Each witness examined the apparatus separately)\.", "That would make the disagreement more interesting, if their observations were indeed separate. I should like to examine the circumstances of each."),
 ("reported_unknown",r"(?:I do not know whether one account was copied from the other|I cannot establish whether the witnesses observed independently)\.", "Then their relation is still an open question. Let us not mistake two voices for two observations."),
)
_VERIFY=re.compile(r"Have you established independent observations\?",re.I)

def relationship(raw):
    for kind,pattern,line in _PATTERNS:
        if re.fullmatch(pattern,raw,re.I):return kind,line
    return None

class SourceDependenceVisit(CompetingReportsVisit):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self._relation=None
    def _comparison_ok(self,choice):
        receipt,record=choice
        return (self._valid(receipt) and self._competing_ok(record)
                and _CHOICE.fullmatch(receipt[2][0])
                and receipt[1]==record[0][1]+1
                and receipt[2][1]=="Neither merely on its own assertion. Establish when and by whom each observation was made, and whether one account is copied from the other.")
    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        choice=self._competing_choice
        relation,self._relation=self._relation,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        if choice and choice[0]==prior and self._comparison_ok(choice):
            selected=relationship(raw)
            if not selected:return reply,trace
            kind,line=selected;mode="source_relationship"
            self.history[-1]=(raw,line)
            receipt=self._question_binding()
            self._relation=(receipt,choice,kind)
        elif relation and relation[0]==prior and self._valid(prior) and self._comparison_ok(relation[1]) and _VERIFY.fullmatch(raw):
            receipt,choice,kind=relation
            selected=relationship(receipt[2][0])
            if not selected or selected!=(kind,receipt[2][1]) or receipt[1]!=choice[0][1]+1:return reply,trace
            mode="source_relationship_verification"
            line="No. I have your account of their relation, not an examination of their records. The inquiry remains open."
            self.history[-1]=(raw,line)
        else:return reply,trace
        comparison,record=choice
        second,origin,statement,second_kind=record
        first,_,topic,first_kind=origin[4][1]
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
                     first_report_turn=first[1],competing_report_turn=second[1],
                     comparison_turn=comparison[1],relation_turn=receipt[1],source_relation=kind,
                     relationship_statement=receipt[2][0],claim_source="visitor_statement",
                     independence_verified=False,verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
