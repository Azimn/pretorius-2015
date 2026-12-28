"""Distinguish a visitor's report from the doctor's own observations."""
import re
from pach_reassess_repeat import ReassessRepeatVisit, restatement, _ASK
from pach_opinions500 import BANK

SOURCE_STATUS = "hybrid-integrated-source-status-offline"
_QUERIES = {
    "observation": re.compile(r"Did you see that yourself\?", re.I),
    "established": re.compile(r"Is that actually established\?", re.I),
    "testimony": re.compile(r"Are you relying on my account\?", re.I),
}
_LINES = {
    "observation": ("No. I have your account of the inquiry, not the thing before my eyes.",
                    "No. You have described the difficulty of the inquiry; I have examined nothing myself."),
    "established": ("Not established. Your report is a reason to examine the matter, not a demonstration.",
                    "Certainly not. We have not even established the finding on which a judgment could rest."),
    "testimony": ("Precisely. I am considering your account provisionally. The thing itself has yet to be examined.",
                  "Your account describes an inconclusive inquiry, not what the result would have been."),
}

def source_reply(text, kind):
    for key, pattern in _QUERIES.items():
        if pattern.fullmatch(text):
            return key, _LINES[key][kind in ("unresolved_inspection", "incomplete_document")]
    return None

class SourceStatusVisit(ReassessRepeatVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._source_status = None

    def _valid_status(self, receipt, view):
        assessment, source, ack = view
        if not self._source_ok(source, ack, assessment) or not self._valid(receipt):
            return False
        if receipt == assessment:
            return True
        return (receipt[1] == assessment[1]+1 and
                _ASK.fullmatch(receipt[2][0]) is not None and
                restatement(source[2], source[3]) == receipt[2][1])

    def _select_source(self, raw, kind):
        return source_reply(raw, kind)

    def _eligible_source_route(self, raw, trace):
        return trace.get("route") == "repair"

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        repeat=self._repeat_view
        pending,self._source_status=self._source_status,None
        reply,trace=super().turn(text)
        current=self._question_binding()
        if self._repeat_view and self._valid_status(current,self._repeat_view):
            self._source_status=(current,self._repeat_view)
        elif trace.get("route")=="reassess_repeat" and repeat and self._valid_status(current,repeat):
            self._source_status=(current,repeat)
        if not (pending and pending[0]==prior and self._eligible_source_route(raw,trace)
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        receipt, view = pending
        if not self._valid_status(receipt,view): return reply,trace
        assessment,(report,(_,closed),topic,kind),ack=view
        selected=self._select_source(raw,kind)
        if selected is None:return reply,trace
        mode,line=selected
        self.history[-1]=(raw,line)
        self._missed_answer=None
        superseded=trace["route"]
        if superseded=="correction_repair":
            trace["superseded_correction"]=trace.pop("correction")
        trace.update(route="source_status",superseded_route=superseded,topic=topic,
                     retrieved=[BANK[topic].id+":source_status:"+mode],covered=[0],unhandled=[],
                     source_query=mode,source_status_turn=receipt[1],assessment_turn=assessment[1],
                     report_turn=report[1],closure_turn=closed[0][1],
                     finding_statement=report[2][0],finding_kind=kind,
                     claim_source="visitor_statement",verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,
                     assent_inferred=False,question_resolved=False)
        return line,trace
