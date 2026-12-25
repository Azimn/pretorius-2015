"""One fresh topic question on explicit return after a completed exchange.

Visit-local, exact delivered closure and greeting custody; never a stored fact,
an assertion of continued preference, or a revival of a stale answer slot.
"""
from dataclasses import replace
import re
from pach_objection_acknowledgment import ObjectionAcknowledgmentVisit
from pach_question_return import SLOTS
from pach_motivation import ADDITIONAL
from pach_answer_followthrough import SCENT
from pach_missed_answer import single_statement
from pach_observation import clean

TOPIC_REENTRY = "hybrid-integrated-topic-reentry-offline"
PREVIOUS = {
    ("printing","ink_scent"): ("We were speaking of the scent of ink.", "So the scent still appeals to you. I hope the printing does it justice."),
    ("printing","proofs"): ("We were speaking of proofs.", "Then it is still the proofs that occupy your interest. A rather exacting pleasure."),
    ("printing","presswork"): ("We were speaking of the press.", "The press again. I suppose the satisfaction is in seeing what actually comes off it."),
    ("painting","water_light"): ("We were speaking of light upon the water.", "That elusive light again. One might spend an afternoon pursuing it without ever quite securing it."),
}
REPEAT_QUESTION = {
    "printing": "Do you still find the work interesting?",
    "painting": "What is it about the work that keeps your interest?",
}
NEW_QUESTION = {
    "printing": "What part of the work interests you most now?",
    "painting": "What is it in painting that interests you most now?",
}

class TopicReentryVisit(ObjectionAcknowledgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._reentry = None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._reentry=self._reentry,None
        raw=text.strip()
        reply,trace=super().turn(text)
        route,retrieved=trace.get("route"),trace.get("retrieved")
        key=trace.get("subject"),trace.get("answer_kind")
        if route in ("reciprocal_closure","objection_acknowledgment") and key in PREVIOUS:
            self._reentry=(self._question_binding(),key,"closed",self.history[-1])
        if not (pending and pending[0]==prior and single_statement(raw)
                and self.history[-1]==(raw,reply) and trace.get("calls")==0):
            return reply,trace
        _,key,phase,closure=pending
        if route=="habit" and retrieved==["habit:parting"] and phase=="closed":
            self._reentry=(self._question_binding(),key,"parted",closure)
            return reply,trace
        if route=="habit" and retrieved==["habit:welcome"] and phase in ("closed","parted"):
            self._reentry=(self._question_binding(),key,"welcomed",closure)
            return reply,trace
        subject,answer=key
        if phase!="welcomed" or route!="habit" or reply!=REPEAT_QUESTION[subject]:
            return reply,trace
        slot=next(s for s in SLOTS if s.kind==subject)
        if retrieved!=["habit:"+slot.habit] or not re.fullmatch(slot.origin,clean(raw),re.I):
            return reply,trace
        if self._question_slot is not None:
            return reply,trace
        lead, repeat=PREVIOUS[key]
        line=lead+" "+NEW_QUESTION[subject]
        answers=slot.answers+ADDITIONAL[subject]+((SCENT,) if subject=="printing" else ())
        answers=tuple((kind,pattern,repeat if kind==answer else speech) for kind,pattern,speech in answers)
        self.history[-1]=(raw,line)
        self._question_slot=(self._question_binding(),replace(slot,question=line,answers=answers),raw)
        trace.update(route="topic_reentry",superseded_route="habit",
                     retrieved=["topic_reentry:"+subject+":"+answer],
                     covered=[0],unhandled=[],subject=subject,previous_answer_kind=answer,
                     previous_closure=list(closure),greeting=list(prior[2]),
                     question=line,origin=raw,verified_fact=False,commitment_created=False)
        return line,trace
