"""Separate response channel from the receipt of a posted notice.
Visitor testimony only; never a verified external action.
"""
from dataclasses import dataclass,replace
import re
from pach_notice_correction_transfer import NoticeCorrectionTransferVisit
from pach_observation import _QUOTED

NOTICE_CHANNEL="hybrid-integrated-notice-channel-offline"
@dataclass(frozen=True)
class Evidence:
    event:str
    receipt:str
    prior_response:str
    channel:str="unknown"
    response:str="unknown"

# The immediately preceding question asks for the source of the host's answer.
# Exact clauses; no inferred action or attribution to another person.
_SOURCE=re.compile(r"my host (told me in person|spoke to me directly|telephoned me)(?: and (excused me|said i need not come|insisted i attend))?\.",re.I)
def resolve(state,raw):
    m=_SOURCE.fullmatch(raw)
    if not m or state.channel!="unknown":return None
    channel={"telephoned me":"telephone","told me in person":"in_person","spoke to me directly":"direct_spoken"}[m[1].casefold()]
    response={"excused me":"agreed","said i need not come":"agreed","insisted i attend":"objected"}.get(m[2].casefold() if m[2] else "",state.prior_response)
    if response not in ("agreed","objected"):return None
    state=replace(state,channel=channel,response=response)
    line=("Ah, a separate conversation, then. Your host has released you, by your account; that tells us nothing about the fate of the letter."
          if response=="agreed" else
          "So the objection came by another means. The letter is one question, your engagement quite another.")
    return state,"channel_resolved",line

def follow(state,raw):
    if state.channel=="unknown":return resolve(state,raw)
    q=raw.casefold()
    if q=="has my host received it?":
        line=("Not the letter, by your account. The answer came separately."
              if state.receipt=="not_arrived" else "Its arrival remains uncertain. The answer you reported was separate.")
        return state,"receipt_distinct",line
    if q in ("am i still expected to attend?","should i go after all?","have i broken my promise?"):
        line=("According to you, your host excused you directly. Turning up all the same would be a curious form of courtesy."
              if state.response=="agreed" else "Your host still expects you, according to what you tell me. The loss of a letter will not settle that disagreement.")
        return state,"engagement_judgment",line
    if q=="have i told my host?":
        return state,"channel_limits","You reported a separate answer from your host. We have not established that the posted notice arrived."
    return None

class NoticeChannelVisit(NoticeCorrectionTransferVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._channel=None
    def turn(self,text):
        raw=text.strip();binding=self._question_binding()
        pending=self._withdrawal;bound,self._channel=self._channel,None
        reply,trace=super().turn(text)
        if trace.get("answer_kind")=="receipt_consent_conflict" and pending and pending[0]==binding:
            prior=pending[1]
            uncertain=bool(re.search(r"\b(?:doubt|certain)\b",raw,re.I))
            self._channel=(self._question_binding(),Evidence(prior.event,"uncertain" if uncertain else "not_arrived",prior.response))
            return reply,trace
        if not (bound and bound[0]==binding and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=follow(bound[1],raw)
        if result is None:return reply,trace
        state,stage,line=result
        # The legacy frame conflates consent and receipt; do not populate it.
        self._withdrawal=None;self._obligation=None
        self.history[-1]=(raw,line);self._channel=(self._question_binding(),state)
        trace.update(route="notice_channel",superseded_route="repair",
                     retrieved=["notice_channel:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     letter_receipt=state.receipt,response_channel=state.channel,
                     host_response=state.response,verified_fact=False,commitment_created=False)
        return line,trace
