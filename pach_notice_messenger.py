"""Bounded separate channel evidence, including attributed intermediaries.

Only visitor testimony. A messenger's assertion does not settle host consent.
Preserve separate dispatch/receipt and response evidence; expire on topic change.
"""
from dataclasses import dataclass, replace
import re
from pach_notice_channel import NoticeChannelVisit
from pach_observation import _QUOTED

NOTICE_MESSENGER = "hybrid-integrated-notice-messenger-offline"

@dataclass(frozen=True)
class MessengerEvidence:
    event: str
    receipt: str
    channel: str
    reported_response: str
    host_response: str = "unknown"

_RELAY = re.compile(r"a messenger told me (?:my host (said i need not come|insisted i attend)|(i need not come))\.",re.I)
_DIRECT = re.compile(r"my host has now told me directly that i (must attend|need not come)\.",re.I)
_RELAY_REVISION = re.compile(r"the messenger says my host now (insists i come|says i need not come)\.",re.I)

def begin(prior, raw):
    q=raw.casefold()
    if q=="my host told me face to face.":
        state=MessengerEvidence(prior.event,prior.receipt,"in_person",prior.prior_response,prior.prior_response)
        return state,"face_to_face","Ah, in person. That explains the answer, not what became of your letter."
    m=_RELAY.fullmatch(raw)
    if m:
        reported={"said i need not come":"agreed","insisted i attend":"objected"}.get(m[1].casefold() if m[1] else "", "unknown")
        state=MessengerEvidence(prior.event,prior.receipt,"messenger",reported)
        return state,"relay_report",("A message from a third party, then. Did your host actually say those words, or is that the messenger's interpretation?"
            if reported=="unknown" else "A report at second hand. I should ascertain your host's own answer before treating the engagement as settled.")
    return None

def follow(state,raw):
    q=raw.casefold()
    m=_DIRECT.fullmatch(raw)
    if m:
        response="objected" if m[1].casefold()=="must attend" else "agreed"
        return replace(state,channel="direct_spoken",reported_response=response,host_response=response),"direct_resolution",(
            "Ah, from your host this time. The engagement is disputed, whatever became of the letter." if response=="objected"
            else "Then your host has released you, by your account. The letter remains a separate question.")
    m=_RELAY_REVISION.fullmatch(raw)
    if m and state.channel=="messenger":
        response="objected" if m[1].casefold()=="insists i come" else "agreed"
        return replace(state,reported_response=response,host_response="unknown"),"relay_revision","The report has changed. That makes verification more desirable, not less."
    if q=="i am not certain the messenger heard my host correctly." and state.channel=="messenger":
        return replace(state,reported_response="unknown",host_response="unknown"),"relay_doubt","Precisely. An uncertain recollection at second hand is a miserable basis for a decision."
    if q=="my host has now told me the letter arrived.":
        return replace(state,receipt="reported_arrived"),"receipt_updated","Then arrival is now reported by your host. Receipt of the letter does not of itself excuse you."
    if q=="a messenger says the letter arrived, but my host says it did not.":
        return replace(state,receipt="conflicting"),"receipt_conflict","Two incompatible accounts. I should not pretend to know which is correct."
    if q=="has my host received it?":
        line={"not_arrived":"Not according to your account of the letter.",
              "uncertain":"We have not established that it arrived.",
              "reported_arrived":"Your host says it arrived, according to you. That is not an answer to the engagement.",
              "conflicting":"The accounts disagree. Its arrival remains unsettled."}[state.receipt]
        return state,"receipt_question",line
    if q in ("am i still expected to attend?","should i go after all?","have i broken my promise?"):
        line={"unknown":"Do ask your host. I should not take a messenger's word as a release.",
              "agreed":"On your account your host released you. Attending nonetheless would be distinctly odd.",
              "objected":"Your host still expects you, according to your account. The engagement remains disputed."}[state.host_response]
        return state,"engagement_question",line
    if q=="have i told my host?":
        return state,"source_limits","We have your account of a separate answer; that is not proof that your letter was delivered."
    return None

class NoticeMessengerVisit(NoticeChannelVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._messenger=None

    def turn(self,text):
        raw=text.strip(); binding=self._question_binding()
        channel=self._channel
        bound,self._messenger=self._messenger,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=None
        if bound and bound[0]==binding:
            result=follow(bound[1],raw)
        elif channel and channel[0]==binding and channel[1].channel=="unknown":
            result=begin(channel[1],raw)
        if result is None:
            return reply,trace
        state,stage,line=result
        self._channel=None;self._obligation=None;self._withdrawal=None
        self.history[-1]=(raw,line)
        self._messenger=(self._question_binding(),state)
        trace.update(route="notice_messenger",superseded_route="repair",
                     retrieved=["notice_messenger:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     letter_receipt=state.receipt,response_channel=state.channel,
                     reported_response=state.reported_response,host_response=state.host_response,
                     verified_fact=False,commitment_created=False)
        return line,trace
