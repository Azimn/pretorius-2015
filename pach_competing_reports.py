"""Actor-bound conflicting testimony, neither superseding nor proving the other.

The existing observation/assessment receipts establish a local topic, not
the truth of testimony. A distinct account must be explicitly attributed.
"""
import re
from pach_report_revision import ReportRevisionVisit
from pach_inspection_followup import inspection_result
from pach_opinions500 import BANK

COMPETING_REPORTS="hybrid-integrated-competing-reports-offline"
_REPORT=re.compile(r"(?:a (?:second|different)|another) (?:account|witness) (?:says|reports|states)(?::\s+| that )(.+)",re.I)
_CHOICE=re.compile(r"which (?:of those |of the two )?accounts? do you (?:believe|trust)\?",re.I)
_VERIFIED=re.compile(r"have you (?:verified|checked) either account(?: yourself)?\?",re.I)

def competing(raw,topic,first):
    m=_REPORT.fullmatch(raw)
    if not m or len(raw)>260:return None
    statement=m[1]
    new=inspection_result(statement,topic)
    if not new or {first,new[0]}!={"reported_finding","reported_counterfinding"}:return None
    return statement,new[0],"Two accounts, then, and they disagree on the very point at issue. I should want their separate sources, not a vote."

class CompetingReportsVisit(ReportRevisionVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._competing=None
        self._competing_choice=None

    def _competing_ok(self,record):
        receipt,origin,statement,kind=record
        topic,first=origin[4][1][2:]
        return (self._valid(receipt) and self._origin_ok(origin)
                and receipt[1]==origin[1][1]+1
                and competing(receipt[2][0],topic,first)==(statement,kind,receipt[2][1]))

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        origin=self._after_threshold
        if self._source_status and self._source_status[0]==prior:
            p,view=self._source_status;origin=("assessment",p,None,p,view)
        elif self._threshold and self._threshold[0]==prior:
            s,p,view=self._threshold;origin=("source",s,s,p,view)
        pending,self._competing=self._competing,None
        choice,self._competing_choice=self._competing_choice,None
        reply,trace=super().turn(text)
        if not(trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        if origin and origin[1]==prior and self._origin_ok(origin):
            report,_,topic,first=origin[4][1]
            selected=competing(raw,topic,first)
            if not selected:return reply,trace
            statement,kind,line=selected;mode="competing_report"
            self.history[-1]=(raw,line)
            record=(self._question_binding(),origin,statement,kind);self._competing=record
        elif pending and pending[0]==prior and self._competing_ok(pending) and _CHOICE.fullmatch(raw):
            record=pending
            line="Neither merely on its own assertion. Establish when and by whom each observation was made, and whether one account is copied from the other."
            mode="competing_choice";self.history[-1]=(raw,line)
            self._competing_choice=(self._question_binding(),record)
        elif choice and choice[0]==prior and self._valid(choice[0]) and self._competing_ok(choice[1]) and _CHOICE.fullmatch(choice[0][2][0]) and choice[0][1]==choice[1][0][1]+1 and _VERIFIED.fullmatch(raw):
            record=choice[1];mode="competing_verification"
            line="No. I have heard two accounts of the matter, not examined the evidence. The disagreement is a reason to inquire, not a result."
            self.history[-1]=(raw,line)
        else:return reply,trace
        receipt,origin,statement,kind=record
        report,_,topic,first=origin[4][1]
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
                     first_report_turn=report[1],first_report=report[2][0],first_kind=first,
                     competing_report_turn=receipt[1],competing_report=statement,competing_kind=kind,
                     claim_source="visitor_statement",independence_verified=False,verified_fact=False,
                     evidence_received=False,opinion_changed=False,world_state_changed=False,
                     commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
