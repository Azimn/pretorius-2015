"""Reported messenger commission is distinct from message content and receipt."""
from dataclasses import dataclass, replace
import re
from pach_notice_messenger import NoticeMessengerVisit, MessengerEvidence, follow as messenger_follow
from pach_observation import _QUOTED

NOTICE_SERVANT="hybrid-integrated-notice-servant-offline"

@dataclass(frozen=True)
class ServantEvidence:
    message: MessengerEvidence
    commission: str

_COMMISSION=re.compile(r"my host sent word through a servant(?: that i (need not come|must attend))?\.",re.I)
_BARE=re.compile(r"a servant told me i (need not come|must attend)\.",re.I)
_CLARIFY=re.compile(r"the servant says my host sent him to (excuse me|insist i attend)\.",re.I)
def begin(prior, raw):
    m=_COMMISSION.fullmatch(raw)
    if m:
        content={"need not come":"agreed","must attend":"objected"}.get((m[1] or "").lower(),"unknown")
        state=ServantEvidence(MessengerEvidence(prior.event,prior.receipt,"servant",content),"visitor_attributed")
        line=("What precisely did your host send him to say? A servant is a channel, not an answer."
              if content=="unknown" else "Your host appears to have sent a definite answer, by your account. I would distinguish that message from the missing letter.")
        return state,"servant_commission",line
    m=_BARE.fullmatch(raw)
    if m:
        content="agreed" if m[1].lower()=="need not come" else "objected"
        return ServantEvidence(MessengerEvidence(prior.event,prior.receipt,"servant",content),"unknown"),"servant_hearsay","Did the servant bring your host's words, or merely venture his own opinion?"
    return None

def follow(state,raw):
    m=_CLARIFY.fullmatch(raw)
    if m and state.message.channel=="servant":
        content="agreed" if m[1].lower()=="excuse me" else "objected"
        return ServantEvidence(replace(state.message,reported_response=content,host_response="unknown"),"servant_attributed"),"commission_report","That is the servant's account of his instruction. Useful, certainly, but not the same as hearing your host."
    q=raw.casefold()
    if q=="i am not sure my host sent the servant." and state.message.channel=="servant":
        return replace(state,commission="uncertain"),"commission_doubt","Then the authority of the message itself is in doubt. I should enquire rather than assume."
    if q in ("am i still expected to attend?","should i go after all?","have i broken my promise?") and state.message.channel=="servant":
        line=("We have a reported release, not an independently established one. Make certain of your host's meaning rather than appear uninvited." if state.commission=="visitor_attributed" and state.message.reported_response=="agreed" else
              "The reported message requires your attendance. You had better settle the matter with your host." if state.commission=="visitor_attributed" and state.message.reported_response=="objected" else
              "That is not yet settled. Determine what your host actually intended before you decide.")
        return state,"servant_engagement",line
    result=messenger_follow(state.message,raw)
    if result:
        evidence,stage,line=result
        return replace(state,message=evidence),stage,line
    return None

class NoticeServantVisit(NoticeMessengerVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._servant=None
    def turn(self,text):
        raw=text.strip();binding=self._question_binding();channel=self._channel
        bound,self._servant=self._servant,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=None
        if bound and bound[0]==binding:result=follow(bound[1],raw)
        elif channel and channel[0]==binding and channel[1].channel=="unknown":result=begin(channel[1],raw)
        if result is None:return reply,trace
        state,stage,line=result
        self._channel=None;self._messenger=None;self._obligation=None;self._withdrawal=None
        self.history[-1]=(raw,line);self._servant=(self._question_binding(),state)
        trace.update(route="notice_servant",superseded_route="repair",retrieved=["notice_servant:"+stage],
                     covered=[0],unhandled=[],answer_kind=stage,answer_source="visitor_statement",
                     letter_receipt=state.message.receipt,response_channel=state.message.channel,
                     reported_response=state.message.reported_response,host_response=state.message.host_response,
                     commission=state.commission,verified_fact=False,commitment_created=False)
        return line,trace
