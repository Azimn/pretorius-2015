"""A topic-specific evidential threshold, not a promise to perform a test."""
import re
from types import MappingProxyType
from pach_source_status import SourceStatusVisit,source_reply
from pach_opinions500 import BANK

EVIDENCE_THRESHOLD="hybrid-integrated-evidence-threshold-offline"
_ASK={
 "proof":re.compile(r"What would count as proof\?",re.I),
 "test":re.compile(r"How would you test that\?",re.I),
 "settle":re.compile(r"What would settle the question\?",re.I),
}
# Distinguish the missing observation from what would validate a report.
_CRITERIA=MappingProxyType({
 "discovery named for its sponsor":("The observer's dated notes must connect the movement of the needle to its interpretation. The date of the payment is immaterial.",
    "First recover the observer's meaning from his dated notes; only then can we ask whether he discovered anything."),
 "perfectly obedient experiment":("I should want records of trials in which the apparatus was free to register an unwelcome result, and no hand could alter the record.",
    "First establish whether the instrument could register either result. Its agreement with the experimenter proves very little by itself."),
 "apprentice who talks back":("Compare dated examinations of the vessel before and after use, and distinguish its condition from the conduct of the apprentice.",
    "The vessel's condition before use must be established first. An accusation is an exceedingly poor substitute for that examination."),
 "discoveries made by amateurs":("Show me independently calibrated instruments and records made without reference to one another. Then the agreement may be worth something.",
    "First ascertain how each instrument was calibrated and whether the observers could consult one another. Two signatures will not suffice."),
 "genteel coercion":("I should want the dates of refusal and lodging, the terms on which the lodging was held, and evidence of the reason for any change.",
    "First establish whether the lodging changed after the refusal. The reason for a change, if there was one, is a separate inquiry."),
 "tall tower as a place to work":("I should compare recorded inspections before and after the ascent, in more than one trial. The hoist's ingenuity is not the test.",
    "First ascertain the condition of the instrument on either side of the ascent. Without that comparison the arrangement cannot be judged."),
})

def threshold_reply(raw,topic,kind):
    if topic not in _CRITERIA or kind not in ("reported_finding","reported_document_finding","reported_counterfinding","unresolved_inspection","incomplete_document"):
        return None
    for mode,pattern in _ASK.items():
        if pattern.fullmatch(raw):
            return mode,_CRITERIA[topic][kind in ("unresolved_inspection","incomplete_document")]
    return None

class EvidenceThresholdVisit(SourceStatusVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._threshold=None

    def _threshold_ok(self,status,prior,view):
        if not self._valid_status(prior,view) or not self._valid(status):return False
        selected=self._select_source(status[2][0],view[1][3])
        return status[1]==prior[1]+1 and selected is not None and selected[1]==status[2][1]

    def _select_threshold(self, raw, topic, kind):
        return threshold_reply(raw, topic, kind)

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        source=self._source_status
        pending,self._threshold=self._threshold,None
        reply,trace=super().turn(text)
        if trace.get("route")=="source_status" and source and source[0]==prior:
            status=self._question_binding()
            if self._threshold_ok(status,*source):self._threshold=(status,*source)
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        status,previous,view=pending
        if not self._threshold_ok(status,previous,view):return reply,trace
        assessment,(report,(_,closed),topic,kind),ack=view
        selected=self._select_threshold(raw,topic,kind)
        if selected is None:return reply,trace
        mode,line=selected
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="evidence_threshold",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":evidence_threshold:"+mode],covered=[0],unhandled=[],
                     threshold_query=mode,source_status_turn=status[1],assessment_turn=assessment[1],
                     report_turn=report[1],closure_turn=closed[0][1],finding_kind=kind,
                     finding_statement=report[2][0],claim_source="visitor_statement",
                     verified_fact=False,evidence_received=False,opinion_changed=False,
                     world_state_changed=False,commitment_created=False,assent_inferred=False,
                     question_resolved=False,test_performed=False)
        return line,trace
