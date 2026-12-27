"""A delivered question can invite a question of its own before an answer.

Use the existing typed answer slot, never a global why matcher. One explanation
may preserve the pending question, while an explicit refusal closes it. No
visitor fact, consent, action, or enduring belief is inferred.
"""
import re
from pach_documentary_evidence import DocumentaryEvidenceVisit
from pach_motive_reciprocal import single_question
from pach_missed_answer import single_statement
from pach_observation import clean

QUESTION_PURPOSE="hybrid-integrated-question-purpose-offline"
_REASONS={
 "printing":"Because the part of a trade which a man enjoys may be quite different from the part which earns his living. I am curious which it is with you.",
 "painting":"Because taking up a brush is one thing, and discovering what one wants to paint is another. I am curious about the distinction.",
 "bookbinding":"Because the beauty of a binding and the excellence of its construction are not quite the same pursuit. I am curious which interests you.",
 "optics":"Because an optician has to contend with the glass as well as the light. I am curious which part interests you.",
 "gardening":"Because some people are interested in the flower and some in the little business of making it grow. I am curious which it is with you.",
}
_REASON=re.compile(r"why do you ask|what made you ask that|why are you interested|why do you want to know",re.I)
_DECLINE=re.compile(r"i (?:would rather|prefer) not (?:to )?(?:answer|say)",re.I)

def purpose_response(slot,raw,explained=False):
    """Pure, reusable admission. Explanation retains the exact slot once."""
    if slot.kind not in _REASONS:return None
    if single_question(raw) and _REASON.fullmatch(clean(raw)):
        if explained:
            return "repeat","I have told you why. We need not pursue it."
        return "explain",_REASONS[slot.kind]
    if single_statement(raw) and _DECLINE.fullmatch(clean(raw)):
        return "decline","As you please. I am curious, not conducting an interrogation."
    return None

class QuestionPurposeVisit(DocumentaryEvidenceVisit):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self._purpose_explained=None
    def turn(self,text):
        raw=text.strip();before=self._question_binding()
        pending=self._question_slot
        explained,self._purpose_explained=self._purpose_explained,None
        reply,trace=super().turn(text)
        if not (pending and pending[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin=pending
        already=explained==before
        if not (already or before[2][1]==slot.question):
            return reply,trace
        outcome=purpose_response(slot,raw,already)
        if not outcome:return reply,trace
        kind,line=outcome
        self.history[-1]=(raw,line)
        # The prior engine treats this turn as a missed answer. It was neither
        # an answer nor a failed attempt at one; do not revive that repair.
        self._missed_answer=None
        self._question_slot=None
        if kind=="explain":
            binding=self._question_binding()
            self._question_slot=(binding,slot,origin)
            self._purpose_explained=binding
        trace.update(route="question_purpose",superseded_route="repair",
                     retrieved=["question_purpose:"+slot.kind+":"+kind],
                     covered=[0],unhandled=[],subject=slot.kind,answer_kind=kind,
                     question=slot.question,origin=origin,basis_reply=before[2][1],
                     question_retained=kind=="explain",answer_source="authored_opinion",
                     verified_fact=False,commitment_created=False)
        return line,trace
