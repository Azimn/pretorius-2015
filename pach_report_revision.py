"""Actor-local replacement of testimony, not a new verified world fact.

A correction may refer to the immediately delivered assessment, source status
or evidential threshold. The old report stays in the trace. A new report can
be assessed and sourced only from its own delivered receipt.
"""
import re
from pach_source_correction import SourceCorrectionVisit
from pach_inspection_followup import inspection_result
from pach_conditional_revision import revision_reply
from pach_opinions500 import BANK

REPORT_REVISION = "hybrid-integrated-report-revision-offline"
_CORRECT = re.compile(r"Correction: (.+)", re.I)

def correction_result(raw, topic, old_kind):
    match = _CORRECT.fullmatch(raw)
    if not match or len(raw)>260:
        return None
    statement = match[1]
    result = inspection_result(statement, topic)
    if not result or result[0] == old_kind:
        return None
    return statement, result[0], "Very well. That is a correction to your account. " + result[1]

class ReportRevisionVisit(SourceCorrectionVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._after_threshold = None
        self._corrected = None
        self._corrected_view = None

    def _origin_ok(self, origin):
        stage, anchor, status, prior, view = origin
        if not self._valid(anchor) or not self._valid_status(prior,view):
            return False
        if stage == "assessment":
            return anchor == prior and status is None
        if not self._threshold_ok(status,prior,view):
            return False
        if stage == "source":
            return anchor == status
        topic,kind = view[1][2:]
        selected = self._select_threshold(anchor[2][0],topic,kind)
        return (stage == "threshold" and anchor[1] == status[1]+1
                and selected is not None and anchor[2][1] == selected[1])

    def _corrected_ok(self, record):
        binding,origin,statement,kind = record
        view=origin[4]
        topic,old_kind=view[1][2:]
        result=correction_result(binding[2][0],topic,old_kind)
        return (self._valid(binding) and self._origin_ok(origin)
                and binding[1] == origin[1][1]+1
                and result == (statement,kind,binding[2][1]))

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        threshold=self._threshold
        origin,self._after_threshold=self._after_threshold,None
        corrected,self._corrected=self._corrected,None
        assessed,self._corrected_view=self._corrected_view,None
        if self._source_status and self._source_status[0]==prior:
            p,view=self._source_status
            origin=("assessment",p,None,p,view)
        elif threshold and threshold[0]==prior:
            s,p,view=threshold
            origin=("source",s,s,p,view)
        reply,trace=super().turn(text)
        if threshold and threshold[0]==prior and trace.get("route")=="evidence_threshold":
            s,p,view=threshold
            candidate=("threshold",self._question_binding(),s,p,view)
            if self._origin_ok(candidate):
                self._after_threshold=candidate
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        if origin and origin[1]==prior and self._origin_ok(origin):
            report,_,topic,old_kind=origin[4][1]
            result=correction_result(raw,topic,old_kind)
            if result is None:return reply,trace
            statement,kind,line=result
            mode="report_revision"
            self.history[-1]=(raw,line)
            corrected=(self._question_binding(),origin,statement,kind)
            self._corrected=corrected
        elif corrected and corrected[0]==prior and self._corrected_ok(corrected):
            _,origin,statement,kind=corrected
            report,_,topic,old_kind=origin[4][1]
            selected=revision_reply(raw,topic,kind)
            if not selected or selected[0] not in ("conditional_reassessment","revision_reserved"):
                return reply,trace
            mode="corrected_assessment"
            line=selected[1]
            self.history[-1]=(raw,line)
            self._corrected_view=(self._question_binding(),corrected)
        elif assessed and assessed[0]==prior and self._corrected_ok(assessed[1]):
            assessment,corrected=assessed
            binding,origin,statement,kind=corrected
            report,_,topic,old_kind=origin[4][1]
            check=revision_reply(assessment[2][0],topic,kind)
            if not (self._valid(assessment) and assessment[1]==binding[1]+1
                    and check and check[0] in ("conditional_reassessment","revision_reserved")
                    and check[1]==assessment[2][1]):
                return reply,trace
            selected=self._select_source(raw,kind)
            if not selected:return reply,trace
            mode="corrected_source"
            line=selected[1]
            self.history[-1]=(raw,line)
        else:return reply,trace
        self._missed_answer=None
        trace.update(route=mode,superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":"+mode],covered=[0],unhandled=[],
                     prior_finding_statement=report[2][0],prior_finding_kind=old_kind,
                     prior_report_turn=report[1],correction_turn=corrected[0][1],
                     finding_statement=statement,finding_kind=kind,
                     claim_source="visitor_statement",verified_fact=False,
                     evidence_received=False,opinion_changed=False,world_state_changed=False,
                     commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
