"""A named first correction and explicit uncertainty about the second scope."""
import re
from pach_named_second_motive import NamedSecondMotiveVisit
from pach_contextual_motives import _NAMES,_SCOPE
from pach_missed_answer import single_statement
from pach_observation import clean

MOTIVE_UNDECIDED="hybrid-integrated-motive-undecided-offline"
_PAIR=re.compile(r"i meant that (i (?:like|enjoy) .+?) (on (quiet|busy) days|generally),? but (?:i(?: am|'m|’m) not sure|i (?:haven't|haven’t|have not) decided) when (i (?:like|enjoy) .+)",re.I)

def motive_undecided(slot,state,raw):
    if not single_statement(raw):return None
    m=_PAIR.fullmatch(clean(raw))
    if not m:return None
    first,prior,second=state
    allowed=_SCOPE.get((slot.kind,slot.habit),())
    def matches(s):
        return [k for k,p,_ in slot.answers if k in allowed and re.fullmatch(p,s,re.I)]
    if matches(m[1])!=[first] or matches(m[4])!=[second]:return None
    label=m[3].lower() if m[3] else "general"
    when="generally" if label=="general" else f"on {label} days"
    return label,f"Ah, {_NAMES[first]} {when}. As for {_NAMES[second]}, one needn't decide on the instant."

class MotiveUndecidedVisit(NamedSecondMotiveVisit):
    def turn(self,text):
        raw=text.strip();before=self._question_binding();follow=self._contrast_pending
        reply,trace=super().turn(text)
        if not (follow and follow[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin,state=follow
        result=motive_undecided(slot,state,raw)
        if result is None:return reply,trace
        label,line=result
        self.history[-1]=(raw,line)
        self._contrast_pending=None;self._question_slot=None;self._missed_answer=None
        trace.update(route="motive_undecided",superseded_route="repair",
            retrieved=["motive_undecided:"+slot.kind],covered=[0],unhandled=[],
            subject=slot.kind,phase="correct_and_defer",qualified_answers=[
                {"answer_kind":state[0],"context":label},
                {"answer_kind":state[2],"context":None}],
            superseded_context=state[1],second_context_status="visitor_uncertain",
            question=slot.question,origin=origin,basis_reply=before[2][1],
            answer_source="visitor_correction_and_uncertainty",verified_fact=False,
            durable_preference=False,commitment_created=False,contrast_pending=False)
        return line,trace
