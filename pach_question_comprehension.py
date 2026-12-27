"""Clarify a delivered question without pretending the visitor answered it.

One comprehension repair, anchored to the exact delivered slot. Neither
a new answer nor a permanent visitor fact is created.
"""
import re
from pach_question_purpose import QuestionPurposeVisit, purpose_response
from pach_missed_answer import single_statement
from pach_motive_reciprocal import single_question
from pach_observation import clean

QUESTION_COMPREHENSION="hybrid-integrated-question-comprehension-offline"
_WORDING={
 ("printing","occupation"):"I mean which part of preparing a printed page gives you the most satisfaction.",
 ("painting","hobby"):"I mean what first persuaded you to take up a brush. Was it a subject you wished to paint, or something else?",
 ("bookbinding","occupation"):"I mean which part of making or repairing a binding most appeals to you.",
 ("bookbinding","hobby"):"I mean what first attracted you to the craft of binding books.",
 ("optics","occupation"):"I mean which part of working with lenses you find most interesting.",
 ("gardening","hobby"):"I mean what first made you wish to cultivate plants.",
}
_ORIGINAL_QUESTIONS=frozenset(("What part of the work do you like best?","What drew you to it in the first place?"))
_QUESTION=re.compile(r"what do you mean|could you (?:put that another way|explain (?:the|your) question)|would you rephrase (?:that|the question)",re.I)
_STATEMENT=re.compile(r"i (?:don't|do not) understand (?:the|your) question",re.I)

def comprehension_response(slot,raw,clarified=False):
    """Return a scoped conversational act or None; no state or I/O."""
    if (slot.kind,slot.habit) not in _WORDING or slot.question not in _ORIGINAL_QUESTIONS:return None
    body=clean(raw)
    if ((single_question(raw) and _QUESTION.fullmatch(body))
        or (single_statement(raw) and _STATEMENT.fullmatch(body))):
        if clarified:return "close","Never mind. We can dispense with the question."
        return "clarify",_WORDING[slot.kind,slot.habit]
    if clarified:
        result=purpose_response(slot,raw)
        if result and result[0]=="decline":return result
    return None

class QuestionComprehensionVisit(QuestionPurposeVisit):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self._comprehension_binding=None
    def turn(self,text):
        raw=text.strip();before=self._question_binding();pending=self._question_slot
        clarified,self._comprehension_binding=self._comprehension_binding,None
        reply,trace=super().turn(text)
        if not (pending and pending[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin=pending
        already=clarified==before
        if not (already or before[2][1]==slot.question):return reply,trace
        result=comprehension_response(slot,raw,already)
        if result is None:return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._question_slot=None;self._missed_answer=None
        if kind=="clarify":
            binding=self._question_binding()
            self._question_slot=(binding,slot,origin)
            self._comprehension_binding=binding
        trace.update(route="question_comprehension",superseded_route="repair",
                     retrieved=["question_comprehension:"+slot.kind+":"+kind],
                     covered=[0],unhandled=[],subject=slot.kind,answer_kind=kind,
                     question=slot.question,origin=origin,basis_reply=before[2][1],
                     question_retained=kind=="clarify",answer_source="authored_dialogue",
                     verified_fact=False,commitment_created=False)
        return line,trace
