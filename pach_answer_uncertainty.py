"""A visitor can be undecided without refusing or lodging a factual answer."""
import re
from pach_question_comprehension import QuestionComprehensionVisit
from pach_question_purpose import purpose_response
from pach_missed_answer import single_statement
from pach_observation import clean

ANSWER_UNCERTAINTY="hybrid-integrated-answer-uncertainty-offline"
_OPTIONS={
 ("printing","occupation"):"There is no need to choose on the instant. Is it the setting of the type, the reading of the proofs, or something quite different?",
 ("painting","hobby"):"One needn't have a manifesto before taking up a brush. What subject, if any, first interested you?",
 ("bookbinding","occupation"):"A binding is several occupations masquerading as one. Perhaps the sewing appeals to you, or the repair of an old spine?",
 ("bookbinding","hobby"):"Was it the pleasure of making a book sound again, or something else that induced you to try it?",
 ("optics","occupation"):"The glass and the light are rather different problems. What part of making a lens interests you, if any?",
 ("gardening","hobby"):"One might begin with a flower, or with the singular business of persuading a plant to grow. Which was it for you, if either?",
}
_ORIGINAL=frozenset(("What part of the work do you like best?","What drew you to it in the first place?"))
_UNCERTAIN=re.compile(r"i(?: am|['’]m) (?:really )?not (?:sure|certain)|i (?:still |really )?(?:don't|do not) know(?: yet)?|i (?:haven't|have not) (?:decided|made up my mind)(?: yet)?|i (?:can't|cannot) quite say",re.I)

def uncertainty_response(slot,raw,offered=False):
    """Pure bounded admission; alternatives are questions, not visitor facts."""
    key=(slot.kind,slot.habit)
    if key not in _OPTIONS or slot.question not in _ORIGINAL:return None
    if single_statement(raw) and _UNCERTAIN.fullmatch(clean(raw)):
        if offered:return "close","Very well. It need not be settled this evening."
        return "offer",_OPTIONS[key]
    if offered:
        result=purpose_response(slot,raw)
        if result and result[0]=="decline":return result
    return None

class AnswerUncertaintyVisit(QuestionComprehensionVisit):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self._uncertain_binding=None
    def turn(self,text):
        raw=text.strip();before=self._question_binding();pending=self._question_slot
        offered,self._uncertain_binding=self._uncertain_binding,None
        reply,trace=super().turn(text)
        if not (pending and pending[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin=pending
        already=offered==before
        if not (already or before[2][1]==slot.question):return reply,trace
        result=uncertainty_response(slot,raw,already)
        if result is None:return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._question_slot=None;self._missed_answer=None
        if kind=="offer":
            binding=self._question_binding();self._question_slot=(binding,slot,origin)
            self._uncertain_binding=binding
        trace.update(route="answer_uncertainty",superseded_route="repair",
                     retrieved=["answer_uncertainty:"+slot.kind+":"+kind],
                     covered=[0],unhandled=[],subject=slot.kind,answer_kind=kind,
                     question=slot.question,origin=origin,basis_reply=before[2][1],
                     question_retained=kind=="offer",answer_source="authored_dialogue",
                     verified_fact=False,commitment_created=False)
        return line,trace
