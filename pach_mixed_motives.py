"""Consume two explicitly stated motives in one delivered question's scope.

No ranking, inferred preference, visitor record, or follow-up obligation.
Independent of runtime and reusable with a typed QuestionSlot.
"""
import re
from pach_answer_uncertainty import AnswerUncertaintyVisit
from pach_missed_answer import single_statement
from pach_observation import clean

MIXED_MOTIVES="hybrid-integrated-mixed-motives-offline"
_ORIGINAL=frozenset(("What part of the work do you like best?","What drew you to it in the first place?"))
_PAIRS={
 ("printing","occupation",frozenset(("proofs","hand_type"))):
    "The type must be properly set, and the proofs properly read. There is no law requiring you to enjoy the one and detest the other.",
 ("printing","occupation",frozenset(("wages","proofs"))):
    "Wages and the satisfaction of a correct proof. A very reasonable combination; a man needn't starve in the service of a missing comma.",
 ("printing","occupation",frozenset(("wages","hand_type"))):
    "The setting of the type pleases you, and the wages don't displease you. A felicitous arrangement, if the printer can afford it.",
 ("painting","hobby",frozenset(("garden_colours","water_light"))):
    "Garden colours and light on water are rather elusive things. The garden changes its colour under the very same light; perhaps that is what makes both subjects interesting.",
 ("bookbinding","occupation",frozenset(("sewing","spines"))):
    "Sound sewing and sound spines. A book that opens without disintegrating has two very good reasons for doing so.",
 ("bookbinding","hobby",frozenset(("sewing","spines"))):
    "The sewing and the repair of the spine. I can see the pleasure in returning a book to use rather than merely admiring it on a shelf.",
}
def mixed_motives_response(slot,raw):
    if slot.question not in _ORIGINAL or not single_statement(raw):return None
    body=clean(raw)
    if not re.match(r"i\s",body,re.I) or any(c in body for c in ",;!?"):return None
    parts=re.split(r"\s+and\s+",body,flags=re.I)
    if len(parts)!=2:return None
    ids=[]
    for part in parts:
        matched=[key for key,pattern,_ in slot.answers if re.fullmatch(pattern,part,re.I)]
        if len(matched)!=1:return None
        ids.append(matched[0])
    if ids[0]==ids[1]:return None
    line=_PAIRS.get((slot.kind,slot.habit,frozenset(ids)))
    return (tuple(ids),line) if line else None

class MixedMotivesVisit(AnswerUncertaintyVisit):
    def turn(self,text):
        before=self._question_binding();pending=self._question_slot
        raw=text.strip();reply,trace=super().turn(text)
        if not (pending and pending[0]==before and before[2][1]==pending[1].question
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        _,slot,origin=pending
        result=mixed_motives_response(slot,raw)
        if result is None:return reply,trace
        ids,line=result
        self.history[-1]=(raw,line)
        self._question_slot=None;self._missed_answer=None
        trace.update(route="mixed_motives",superseded_route="repair",
                     retrieved=["mixed_motives:"+slot.kind+":"+x for x in ids],
                     covered=[0],unhandled=[],subject=slot.kind,answer_kinds=list(ids),
                     question=slot.question,origin=origin,basis_reply=before[2][1],
                     answer_source="visitor_statement",verified_fact=False,
                     question_retained=False,commitment_created=False)
        return line,trace
