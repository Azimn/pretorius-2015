"""Allow an explicit refusal of the immediately delivered contrast question."""
import re
from pach_contrast_clarification import ContrastClarificationVisit
from pach_missed_answer import single_statement
from pach_observation import clean

CONTRAST_DECLINE="hybrid-integrated-contrast-decline-offline"
_BOUNDARY=re.compile(
    r"(?:i (?:would rather|prefer)|i['’]d rather) not (?:to )?(?:answer|say|distinguish between them)"
    r"|(?:i would|i['’]d) rather leave that undecided"
    r"|i (?:don't|do not) wish to make that distinction",re.I)
_LINES={
    ("printing","occupation"):"Very well. One needn't set every preference in type.",
    ("bookbinding","occupation"):"As you please. I have no wish to make an examination of your trade.",
    ("bookbinding","hobby"):"Quite so. A pleasure needn't be subjected to an examination.",
}

def contrast_decline_response(slot,raw):
    """Pure bounded recognition of a refusal; no answer or preference implied."""
    if not single_statement(raw) or not _BOUNDARY.fullmatch(clean(raw)):
        return None
    return _LINES.get((slot.kind,slot.habit))

class ContrastDeclineVisit(ContrastClarificationVisit):
    def turn(self,text):
        raw=text.strip();before=self._question_binding();follow=self._contrast_pending
        reply,trace=super().turn(text)
        if not (follow and follow[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin,state=follow
        line=contrast_decline_response(slot,raw)
        if line is None:return reply,trace
        self.history[-1]=(raw,line)
        self._contrast_pending=None;self._question_slot=None;self._missed_answer=None
        trace.update(route="contrast_decline",superseded_route="repair",
            retrieved=["contrast_decline:"+slot.kind],covered=[0],unhandled=[],
            subject=slot.kind,phase="decline",qualified_answers=[
                {"answer_kind":state[0],"context":state[1]},
                {"answer_kind":state[2],"context":None}],
            question=slot.question,origin=origin,basis_reply=before[2][1],
            answer_source="visitor_boundary",verified_fact=False,durable_preference=False,
            commitment_created=False,contrast_pending=False)
        return line,trace
