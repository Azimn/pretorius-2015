"""Read two context-qualified motives from one adjacent delivered question.
The circumstances are finite labels, not inferred or durable preferences.
"""
import re
from pach_mixed_motives import MixedMotivesVisit, _ORIGINAL
from pach_missed_answer import single_statement
from pach_observation import clean

CONTEXTUAL_MOTIVES="hybrid-integrated-contextual-motives-offline"
# Authored phrases, not extracted visitor text.
_NAMES={"proofs":"the proofs","hand_type":"setting type by hand","wages":"the wages",
        "sewing":"the sewing","spines":"repairing spines"}
_SCOPE={
 ("printing","occupation"):frozenset(("proofs","hand_type","wages")),
 ("bookbinding","occupation"):frozenset(("sewing","spines")),
 ("bookbinding","hobby"):frozenset(("sewing","spines")),
}
_ENDINGS={
 ("printing","occupation"):"I should not care to prescribe a printer's pleasures by the clock.",
 ("bookbinding","occupation"):"The book, I dare say, is indifferent to the state of your afternoon.",
 ("bookbinding","hobby"):"A useful distinction, if the work is undertaken for pleasure.",
}

def contextual_motives_response(slot,raw):
    scope=(slot.kind,slot.habit)
    if slot.question not in _ORIGINAL or scope not in _SCOPE or not single_statement(raw):
        return None
    body=clean(raw)
    if any(c in body for c in ";!?"):return None
    parts=re.split(r",?\s+but\s+",body,flags=re.I)
    if len(parts)!=2:return None
    pairs=[]
    for part in parts:
        m=re.fullmatch(r"(i (?:like|enjoy) .+) on (quiet|busy) days",part,re.I)
        if not m:return None
        matched=[key for key,pattern,_ in slot.answers
                 if key in _SCOPE[scope] and re.fullmatch(pattern,m[1],re.I)]
        if len(matched)!=1:return None
        pairs.append((matched[0],m[2].lower()))
    if pairs[0][0]==pairs[1][0] or pairs[0][1]==pairs[1][1]:return None
    by_context={c:_NAMES[k] for k,c in pairs}
    line=f"Ah, {by_context['quiet']} on quiet days and {by_context['busy']} on busy ones. "+_ENDINGS[scope]
    return tuple(pairs),line

class ContextualMotivesVisit(MixedMotivesVisit):
    def turn(self,text):
        before=self._question_binding();pending=self._question_slot
        raw=text.strip();reply,trace=super().turn(text)
        if not (pending and pending[0]==before and before[2][1]==pending[1].question
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin=pending
        result=contextual_motives_response(slot,raw)
        if result is None:return reply,trace
        pairs,line=result
        self.history[-1]=(raw,line)
        self._question_slot=None;self._missed_answer=None
        trace.update(route="contextual_motives",superseded_route="repair",
                     retrieved=["contextual_motives:"+slot.kind+":"+k+":"+c for k,c in pairs],
                     covered=[0],unhandled=[],subject=slot.kind,
                     qualified_answers=[{"answer_kind":k,"context":c} for k,c in pairs],
                     question=slot.question,origin=origin,basis_reply=before[2][1],
                     answer_source="visitor_statement",verified_fact=False,
                     durable_preference=False,question_retained=False,commitment_created=False)
        return line,trace
