"""Accept a named correction to the first motive, not an answer to the second."""
import re
from pach_contrast_correction import ContrastCorrectionVisit
from pach_contextual_motives import _NAMES, _SCOPE
from pach_missed_answer import single_statement
from pach_observation import clean

FIRST_MOTIVE_CORRECTION="hybrid-integrated-first-motive-correction-offline"
_CORRECT=re.compile(r"i meant that (i (?:like|enjoy) .+?) (on (quiet|busy) days|generally)",re.I)

def first_motive_correction(slot,state,raw):
    if not single_statement(raw):return None
    m=_CORRECT.fullmatch(clean(raw))
    if not m:return None
    first,prior,second=state
    hits=[k for k,p,_ in slot.answers if k in _SCOPE.get((slot.kind,slot.habit),()) and re.fullmatch(p,m[1],re.I)]
    if hits!=[first]:return None
    label=m[3].lower() if m[3] else "general"
    when="generally" if label=="general" else f"on {label} days"
    line=f"Ah, {_NAMES[first]} {when}. We needn't settle the question of {_NAMES[second]} just now."
    return label,line

class FirstMotiveCorrectionVisit(ContrastCorrectionVisit):
    def turn(self,text):
        raw=text.strip();before=self._question_binding();follow=self._contrast_pending
        reply,trace=super().turn(text)
        if not (follow and follow[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin,state=follow
        result=first_motive_correction(slot,state,raw)
        if result is None:return reply,trace
        label,line=result
        self.history[-1]=(raw,line)
        self._contrast_pending=None;self._question_slot=None;self._missed_answer=None
        trace.update(route="first_motive_correction",superseded_route="repair",
            retrieved=["first_motive_correction:"+slot.kind],covered=[0],unhandled=[],
            subject=slot.kind,phase="correct_first",qualified_answers=[
                {"answer_kind":state[0],"context":label},
                {"answer_kind":state[2],"context":None}],
            superseded_context=state[1],question=slot.question,origin=origin,
            basis_reply=before[2][1],answer_source="visitor_correction",
            verified_fact=False,durable_preference=False,commitment_created=False,
            contrast_pending=False)
        return line,trace
