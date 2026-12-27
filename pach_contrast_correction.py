"""Correct a just-delivered contrast using explicit scope for both motives."""
import re
from pach_contrast_decline import ContrastDeclineVisit
from pach_contextual_motives import _NAMES
from pach_missed_answer import single_statement
from pach_observation import clean

CONTRAST_CORRECTION="hybrid-integrated-contrast-correction-offline"
_BOTH=re.compile(r"(?:i meant|actually,?) both (on (quiet|busy) days|generally)",re.I)

def contrast_correction(state,raw):
    """Return explicit replacement scope and original expression; no inferred facts."""
    if not single_statement(raw):
        return None
    m=_BOTH.fullmatch(clean(raw))
    if not m:return None
    first,prior,second=state
    label=m[2].lower() if m[2] else "general"
    when="generally" if label=="general" else f"on {label} days"
    lead="Ah, the distinction was not in the circumstances." if label==prior else "Ah, I had understood you differently."
    return label,f"{lead} Both {_NAMES[first]} and {_NAMES[second]} {when}. Quite."

class ContrastCorrectionVisit(ContrastDeclineVisit):
    def turn(self,text):
        raw=text.strip();before=self._question_binding();follow=self._contrast_pending
        reply,trace=super().turn(text)
        if not (follow and follow[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin,state=follow
        result=contrast_correction(state,raw)
        if result is None:return reply,trace
        label,line=result
        self.history[-1]=(raw,line)
        self._contrast_pending=None;self._question_slot=None;self._missed_answer=None
        trace.update(route="contrast_correction",superseded_route="repair",
            retrieved=["contrast_correction:"+slot.kind],covered=[0],unhandled=[],
            subject=slot.kind,phase="correct",qualified_answers=[
                {"answer_kind":state[0],"context":label},
                {"answer_kind":state[2],"context":label}],
            superseded_context=state[1],question=slot.question,origin=origin,
            basis_reply=before[2][1],answer_source="visitor_correction",
            verified_fact=False,durable_preference=False,commitment_created=False,
            contrast_pending=False)
        return line,trace
