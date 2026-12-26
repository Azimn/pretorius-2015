"""Bounded social invitation and obligation grammar, with explicit promise distinction.

The frame is visitor-local, not a commitment ledger. Only an actual delivered
adjacent pair keeps it live. No decision or action is made for the visitor.
"""
import re
from dataclasses import dataclass
from pach_kindness import KindnessVisit
from pach_observation import _QUOTED

SOCIAL_OBLIGATION = "hybrid-integrated-social-obligation-offline"
_PERSON = r"(?:my (?:cousin|neighbor|neighbour|friend|colleague)|(?:a|an) (?:old acquaintance|friend|colleague|neighbor|neighbour))"
_EVENT = r"(?P<event>dinner|supper|tea|a lecture|a concert|a reception|a recital)"
_OPEN = re.compile(rf"{_PERSON} (?:(?:has )?invited me to|asked me to attend) {_EVENT}(?:,|\. We have very little in common now,) but I feel obliged to (?:accept|go|attend)\.", re.I)

@dataclass(frozen=True)
class Frame:
    event: str
    promise: str = "unknown"

def respond(frame, raw):
    """Interpret a complete, explicitly scoped move, not arbitrary keywords."""
    q=raw.casefold()
    if q in ("i have already promised to attend.", "i promised to go.", "i have accepted already."):
        return Frame(frame.event,"accepted"),"accepted","A promise is rather more substantial than an invitation. Can you still keep it?"
    if q in ("i have not accepted yet.", "i haven't promised anything.", "i did not accept."):
        return Frame(frame.event,"unaccepted"),"unaccepted","Then you have promised nothing. A civil refusal is quite sufficient."
    if q in ("i would rather stay at home.", "there is no quarrel between us. i simply have other things i would rather do."):
        return frame,"preference","A perfectly respectable preference. Have you given your word to go?"
    if q in ("we knew one another through work years ago. we have not spoken for months.", "i like him well enough, but our conversations invariably return to the same subject."):
        return frame,"relationship","Past acquaintance need not entail perpetual attendance. Have you actually accepted?"
    if q in ("would it be rude to refuse?", "would it be impolite to decline?"):
        line={"accepted":"After accepting, I should explain the change as early as possible. A promise deserves that much.",
              "unaccepted":"Not in the least, provided you decline civilly.",
              "unknown":"That depends upon whether you have already accepted. There is a difference between declining and withdrawing."}[frame.promise]
        return frame,"judgment",line
    if q in ("would a shorter visit be enough?", "i am not persuaded that courtesy requires an entire evening."):
        return frame,"alternative","Quite. A shorter visit may be agreeable, if your host is amenable."
    if q in ("perhaps i shall suggest a shorter visit.", "perhaps i shall explain my difficulty."):
        return None,"close","A sensible arrangement to propose. I should not presume the other party has agreed."
    if q in ("i think i shall decline.", "i shall refuse the invitation."):
        line=("Then explain your withdrawal rather than pretending you never accepted." if frame.promise=="accepted"
              else "Very well. There is no virtue in accepting an invitation merely to resent it.")
        return None,"close",line
    return None

class SocialObligationVisit(KindnessVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._obligation=None

    def turn(self,text):
        raw=text.strip()
        binding=self._question_binding()
        pending,self._obligation=self._obligation,None
        reply,trace=super().turn(text)
        match=_OPEN.fullmatch(raw)
        if (match and trace.get("route")=="habit" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)
                and reply=="An invitation isn't a summons. Decline if you don't wish to go."):
            self._obligation=(self._question_binding(),Frame(match["event"].casefold()))
            return reply,trace
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        if match:
            frame=Frame(match["event"].casefold())
            result=(frame,"opening","An invitation is not a summons. Have you actually accepted?")
        elif pending and pending[0]==binding:
            result=respond(pending[1],raw)
        else:
            result=None
        if result is None: return reply,trace
        frame,stage,line=result
        self.history[-1]=(raw,line)
        if frame is not None:
            self._obligation=(self._question_binding(),frame)
        trace.update(route="social_obligation",superseded_route="repair",
                     retrieved=["social_obligation:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     promise_status=frame.promise if frame else "closed",
                     verified_fact=False,commitment_created=False)
        return line,trace
