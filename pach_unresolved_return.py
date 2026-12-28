"""Bounded actor-local reopening of an explicitly unresolved inquiry."""
import re
from types import MappingProxyType
from pach_conditional_revision import ConditionalRevisionVisit
from pach_inspection_followup import inspection_result
from pach_opinions500 import BANK,topic_key
from pach_missed_answer import single_statement
from pach_motive_reciprocal import single_question

UNRESOLVED_RETURN="hybrid-integrated-unresolved-return-offline"
QUESTIONS=MappingProxyType({
 "discovery named for its sponsor":"We had not established the meaning of the movement of the needle. Have you learnt what the observer made of it?",
 "perfectly obedient experiment":"Ah, the obedient apparatus. Did you discover whether it could record an inconvenient result?",
 "apprentice who talks back":"We had not established the condition of the vessel before use. What did a further examination disclose?",
 "discoveries made by amateurs":"We left their independence in doubt. Were the instruments tested separately after all?",
 "genteel coercion":"We had not settled the matter of the lodging. What has come to light?",
 "tall tower as a place to work":"Yes, the hoist. What have you learnt about the condition of the instrument after the ascent?",
})
_REOPEN=re.compile(r"(?:may we return to the question of (.+)\?|i should like to return to the question of (.+)\.)",re.I)
def reopen_topic(raw):
    if not isinstance(raw,str) or len(raw)>160:return None
    m=_REOPEN.fullmatch(raw.strip())
    if not m or not (single_question(raw) or single_statement(raw)):return None
    if not re.fullmatch(r"[a-z ]+",m.group(1) or m.group(2),re.I):return None
    topic=topic_key(m.group(1) or m.group(2))
    return topic if topic in QUESTIONS else None

class UnresolvedReturnVisit(ConditionalRevisionVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._unresolved=None
        self._reopened=None

    def _valid(self,receipt):
        actor,index,pair=receipt
        return actor==self.visitor and 0<index<=len(self.history) and self.history[index-1]==pair

    def _valid_closure(self,closed):
        receipt,topic,report,kind=closed
        selected=inspection_result(report,topic)
        return (self._valid(receipt) and receipt[1]>1 and selected is not None
                and selected[0]==kind and self.history[receipt[1]-2]==(report,selected[1]))

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._reopened=self._reopened,None
        closed=self._unresolved
        # The closure remains a conversational receipt, not durable memory.
        if closed and (not self._valid_closure(closed) or prior[1]-closed[0][1]>8):
            self._unresolved=closed=None
        reply,trace=super().turn(text)
        if trace.get("route")=="conditional_revision" and trace.get("revision_kind")=="unresolved_closure":
            self._unresolved=(self._question_binding(),trace["topic"],trace["finding_statement"],trace["finding_kind"])
            return reply,trace
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic=reopen_topic(raw)
        if closed and topic==closed[1]:
            receipt,topic,report,kind=closed
            line=QUESTIONS[topic] if kind in ("unresolved_inspection","incomplete_document") else "We left that report unsubstantiated. Have you anything further on the matter?"
            self.history[-1]=(raw,line)
            self._missed_answer=None
            self._unresolved=None
            self._reopened=(self._question_binding(),closed)
            mode="reopened_question"
        elif pending and pending[0]==prior and self._valid_closure(pending[1]):
            _,(receipt,topic,report,kind)=pending
            selected=inspection_result(raw,topic)
            if selected is None:return reply,trace
            new_kind,line=selected
            if new_kind=="unresolved_inspection":
                line="Then we are no further forward. I shall not turn a difficulty in the inquiry into a conclusion."
            self.history[-1]=(raw,line)
            self._missed_answer=None
            mode="reopened_report"
            trace.update(new_finding_kind=new_kind,new_finding_statement=raw,claim_source="visitor_statement")
        else:return reply,trace
        trace.update(route="unresolved_return",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":unresolved_return:"+mode],covered=[0],unhandled=[],
                     return_kind=mode,closure_turn=receipt[1],closure_reply=receipt[2][1],
                     prior_finding_statement=report,prior_finding_kind=kind,
                     verified_fact=False,evidence_received=False,opinion_changed=False,world_state_changed=False,
                     commitment_created=False,assent_inferred=False,question_resolved=False)
        return line,trace
