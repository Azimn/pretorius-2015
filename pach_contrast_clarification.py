"""Resolve one missing circumstance in a visitor's adjacent contrasted motives.

Only explicit labels are admitted. No durable visitor preference or fact.
"""
import re
from pach_contextual_motives import ContextualMotivesVisit, _NAMES, _SCOPE
from pach_mixed_motives import _ORIGINAL
from pach_missed_answer import single_statement
from pach_observation import clean

CONTRAST_CLARIFICATION="hybrid-integrated-contrast-clarification-offline"

def contrast_question(slot, raw):
    scope=(slot.kind,slot.habit)
    if slot.question not in _ORIGINAL or scope not in _SCOPE or not single_statement(raw):
        return None
    body=clean(raw)
    if any(c in body for c in ";!?"):return None
    parts=re.split(r",?\s+but\s+",body,flags=re.I)
    if len(parts)!=2:return None
    m=re.fullmatch(r"(i (?:like|enjoy) .+) on (quiet|busy) days",parts[0],re.I)
    if not m or not re.match(r"i (?:like|enjoy) ",parts[1],re.I):return None
    ids=[]
    for text in (m[1],parts[1]):
        hits=[k for k,p,_ in slot.answers if k in _SCOPE[scope] and re.fullmatch(p,text,re.I)]
        if len(hits)!=1:return None
        ids.append(hits[0])
    if ids[0]==ids[1]:return None
    first,second=ids; context=m[2].lower()
    other="busy" if context=="quiet" else "quiet"
    line=f"Ah, {_NAMES[first]} on {context} days. And {_NAMES[second]}: on {other} days, or generally?"
    return (first,context,second),line

def contrast_answer(state,raw):
    if not single_statement(raw):return None
    body=clean(raw).lower()
    if body=="generally":label="general"
    else:
        m=re.fullmatch(r"on (quiet|busy) days",body)
        if not m:return None
        label=m[1]
    first,context,second=state
    qualifier="generally" if label=="general" else f"on {label} days"
    return label,f"I see. {_NAMES[first].capitalize()} on {context} days, and {_NAMES[second]} {qualifier}. A distinction worth making."

class ContrastClarificationVisit(ContextualMotivesVisit):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw)
        self._contrast_pending=None

    def turn(self,text):
        raw=text.strip();before=self._question_binding();pending=self._question_slot
        follow,self._contrast_pending=self._contrast_pending,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        if follow and follow[0]==before:
            _,slot,origin,state=follow
            result=contrast_answer(state,raw)
            if result is None:return reply,trace
            label,line=result
            qualified=[{"answer_kind":state[0],"context":state[1]},{"answer_kind":state[2],"context":label}]
            phase="resolve"
        elif pending and pending[0]==before and before[2][1]==pending[1].question:
            _,slot,origin=pending
            result=contrast_question(slot,raw)
            if result is None:return reply,trace
            state,line=result
            qualified=[{"answer_kind":state[0],"context":state[1]},{"answer_kind":state[2],"context":None}]
            phase="clarify"
        else:return reply,trace
        self.history[-1]=(raw,line);self._question_slot=None;self._missed_answer=None
        if phase=="clarify":self._contrast_pending=(self._question_binding(),slot,origin,state)
        trace.update(route="contrast_clarification",superseded_route="repair",
            retrieved=["contrast_clarification:"+slot.kind+":"+phase],covered=[0],unhandled=[],
            subject=slot.kind,phase=phase,qualified_answers=qualified,question=slot.question,
            origin=origin,basis_reply=before[2][1],answer_source="visitor_statement",
            verified_fact=False,durable_preference=False,commitment_created=False,
            contrast_pending=phase=="clarify")
        return line,trace
