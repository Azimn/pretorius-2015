"""Resolve a named second motive without reassigning the first qualifier."""
import re
from pach_first_motive_correction import FirstMotiveCorrectionVisit
from pach_contextual_motives import _NAMES,_SCOPE
from pach_missed_answer import single_statement
from pach_observation import clean

NAMED_SECOND_MOTIVE="hybrid-integrated-named-second-motive-offline"
_NAMED=re.compile(r"as for (.+?),? i meant (on (quiet|busy) days|generally)",re.I)

def named_second_motive(slot,state,raw):
    if not single_statement(raw):return None
    m=_NAMED.fullmatch(clean(raw))
    if not m:return None
    first,prior,second=state
    name=m[1].rstrip(",").strip().lower()
    hits=[k for k,p,_ in slot.answers if k in _SCOPE.get((slot.kind,slot.habit),()) and
          (name==_NAMES[k] or re.fullmatch(p,name,re.I))]
    if hits!=[second]:return None
    label=m[3].lower() if m[3] else "general"
    when="generally" if label=="general" else f"on {label} days"
    first_when="generally" if prior=="general" else f"on {prior} days"
    line=f"Ah, {_NAMES[first]} {first_when}, and {_NAMES[second]} {when}. Quite."
    return label,line

class NamedSecondMotiveVisit(FirstMotiveCorrectionVisit):
    def turn(self,text):
        raw=text.strip();before=self._question_binding();follow=self._contrast_pending
        reply,trace=super().turn(text)
        if not (follow and follow[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin,state=follow
        result=named_second_motive(slot,state,raw)
        if result is None:return reply,trace
        label,line=result
        self.history[-1]=(raw,line)
        self._contrast_pending=None;self._question_slot=None;self._missed_answer=None
        trace.update(route="named_second_motive",superseded_route="repair",
            retrieved=["named_second_motive:"+slot.kind],covered=[0],unhandled=[],
            subject=slot.kind,phase="resolve_named_second",qualified_answers=[
                {"answer_kind":state[0],"context":state[1]},
                {"answer_kind":state[2],"context":label}],
            question=slot.question,origin=origin,basis_reply=before[2][1],
            answer_source="visitor_statement",verified_fact=False,durable_preference=False,
            commitment_created=False,contrast_pending=False)
        return line,trace
