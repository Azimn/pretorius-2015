"""Bounded paraphrase transfer with explicit notice/consent conflict handling."""
import re
from pach_notice_correction import NoticeCorrectionVisit
from pach_obligation_withdrawal import Withdrawal
from pach_observation import _QUOTED

NOTICE_CORRECTION_TRANSFER="hybrid-integrated-notice-correction-transfer-offline"
# Complete clauses only; no substring search, quoted reports or inferred actors.
_ARRIVAL_FALSE=re.compile(
    r"(?:it turns out my (?:letter|note) never arrived|"
    r"apparently my host did not receive (?:my|the) (?:letter|note))\.",re.I)
_ARRIVAL_UNCERTAIN=re.compile(
    r"(?:i cannot be certain my (?:letter|note) reached my host|"
    r"i doubt that my (?:letter|note) ever reached my host)\.",re.I)
_CONSENT=[
    (re.compile(r"my host now insists that i (?:attend|come)\.",re.I),
     "agreed","objected","consent_retracted","Then your host has reversed his decision. The engagement is disputed again."),
    (re.compile(r"my host has agreed to let me withdraw after all\.",re.I),
     "objected","agreed","consent_corrected","Ah, a release at last, according to your account. There is little virtue in attending all the same."),
    (re.compile(r"my host merely acknowledged my (?:letter|note)\.",re.I),
     "agreed","acknowledged","consent_downgraded","A mere acknowledgement is not a release. Let us not mistake good manners for consent."),
    (re.compile(r"i am uncertain whether my host has released me\.",re.I),
     "agreed","unknown","consent_uncertain","Then I would not regard the matter as settled. What precisely did your host say?"),
]

def transfer(frame,raw):
    arrival_false=_ARRIVAL_FALSE.fullmatch(raw)
    arrival_uncertain=_ARRIVAL_UNCERTAIN.fullmatch(raw)
    if (arrival_false or arrival_uncertain) and frame.response in ("acknowledged","agreed","objected"):
        if frame.response in ("agreed","objected"):
            # Delivery conflict does not prove consent reversal. Preserve the old
            # statement in history, withhold settled judgment until reconciled.
            return Withdrawal(frame.event,"sent","unknown"),"receipt_consent_conflict",(
                "But you reported an answer from your host. Did that come by some other means? Until we establish that, I should not treat the engagement as settled.")
        return Withdrawal(frame.event,"sent","unknown"),(
            "receipt_retracted" if arrival_false else "receipt_uncertain"),(
            "Then dispatch is all we can establish from your account. Do find out whether your host received the letter.")
    for pattern,required,response,stage,line in _CONSENT:
        if frame.response==required and pattern.fullmatch(raw):
            return Withdrawal(frame.event,"told",response),stage,line
    return None

class NoticeCorrectionTransferVisit(NoticeCorrectionVisit):
    def turn(self,text):
        raw=text.strip();binding=self._question_binding();pending=self._withdrawal
        reply,trace=super().turn(text)
        if not (pending and pending[0]==binding and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)
                and not _QUOTED.search(raw)):
            return reply,trace
        result=transfer(pending[1],raw)
        if result is None:return reply,trace
        frame,stage,line=result
        self._obligation=None
        self.history[-1]=(raw,line)
        self._withdrawal=(self._question_binding(),frame)
        trace.update(route="notice_correction_transfer",superseded_route="repair",
                     retrieved=["notice_correction_transfer:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     withdrawal_notice=frame.notice,host_response=frame.response,
                     verified_fact=False,commitment_created=False)
        return line,trace
