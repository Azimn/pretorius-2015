"""Visitor-reported withdrawal and response, not actual third-party execution."""
import re
from dataclasses import dataclass
from pach_obligation_revision import ObligationRevisionVisit
from pach_social_obligation import _EVENT
from pach_observation import _QUOTED

OBLIGATION_WITHDRAWAL="hybrid-integrated-obligation-withdrawal-offline"
_WITHDRAW=re.compile(rf"i (?:have withdrawn|withdrew) my acceptance(?: of the invitation to {_EVENT})?\.",re.I)
_TOLD={"i have told my host i cannot attend.","i told my host i could not attend."}
_HOST={
 "my host accepted my withdrawal.":"agreed",
 "my host has agreed to my withdrawal.":"agreed",
 "my host objects to my withdrawal.":"objected",
 "my host has objected to my withdrawal.":"objected",
 "my host has acknowledged my message.":"acknowledged",
 "my host has not answered yet.":"unanswered",
 "my host has not yet replied.":"unanswered",
}
@dataclass(frozen=True)
class Withdrawal:
    event:str
    notice:str
    response:str="unknown"

def opening(frame,raw):
    if frame.promise!="accepted":return None
    m=_WITHDRAW.fullmatch(raw)
    if m and (m["event"] is None or m["event"].casefold()==frame.event):
        return Withdrawal(frame.event,"reported"),"withdrawal","Well, that is a withdrawal, not a refusal. Have you acquainted your host with it?"
    if raw.casefold() in _TOLD:
        return Withdrawal(frame.event,"told"),"notice","At least you have informed your host. What did the other party say?"
    return None

def follow(frame,raw):
    q=raw.casefold()
    if q in _TOLD:
        # Repeating a notice is not a new withdrawal or correction.
        if frame.response!="unknown":
            return Withdrawal(frame.event,"told",frame.response),"notice_repeated","Quite. You have told me of the notice already. We need not begin the affair all over again."
        return Withdrawal(frame.event,"told"),"notice","Very well. You have informed your host; has there been any reply?"
    if q in _HOST:
        status=_HOST[q]
        line={
            "agreed":"Ah, an amicable release. That is rather different from abandoning an engagement without a word.",
            "objected":"Then there is plainly a disagreement. Announcing a withdrawal does not oblige your host to welcome it.",
            "acknowledged":"Receipt, my dear, is not consent. Did your host agree to release you?",
            "unanswered":"Silence is a singularly poor form of assent. I should wait for an answer if there is time.",
        }[status]
        return Withdrawal(frame.event,frame.notice if status=="unanswered" else "told",status),"host_"+status,line
    if q in ("am i still expected to attend?","should i go after all?","have i broken my promise?"):
        line={
            "agreed":"From what you tell me, your host has released you. I see no virtue in appearing all the same.",
            "objected":"Your host evidently objects. Explain your difficulty; I cannot settle the engagement from here.",
            "acknowledged":"Your message arrived, apparently. Whether you are released from the engagement is quite another question.",
            "unanswered":"Until your host answers, I cannot tell what is expected. It is the earlier promise that makes this awkward.",
            "unknown":"You gave your word previously. Whether the withdrawal has been accepted is a question for your host.",
        }[frame.response]
        return frame,"judgment",line
    return None

class ObligationWithdrawalVisit(ObligationRevisionVisit):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self._withdrawal=None
    def turn(self,text):
        raw=text.strip();binding=self._question_binding()
        prior=self._obligation;pending,self._withdrawal=self._withdrawal,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        if pending and pending[0]==binding:
            result=follow(pending[1],raw)
        elif prior and prior[0]==binding:
            result=opening(prior[1],raw)
        else:result=None
        if result is None:return reply,trace
        frame,stage,line=result
        self._obligation=None
        self.history[-1]=(raw,line)
        self._withdrawal=(self._question_binding(),frame)
        trace.update(route="obligation_withdrawal",superseded_route="repair",
                     retrieved=["obligation_withdrawal:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     withdrawal_notice=frame.notice,host_response=frame.response,
                     verified_fact=False,commitment_created=False)
        return line,trace
