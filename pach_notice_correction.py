"""Scoped corrections to visitor-reported withdrawal evidence.
A correction changes the conversational account, never the external engagement.
"""
from pach_notice_phrasing import NoticePhrasingVisit
from pach_obligation_withdrawal import Withdrawal
from pach_observation import _QUOTED

NOTICE_CORRECTION="hybrid-integrated-notice-correction-offline"
# Each full utterance describes a distinct evidence change. No wildcard negations,
# implied consent, hypothetical or other-person corrections.
_CORRECTIONS={
    "i was mistaken; my host has not received my note.":("sent","unknown","receipt_retracted","Ah. Then we must distinguish your dispatch from its arrival. Your host has not received it, by your revised account."),
    "i am not sure my host received my note after all.":("sent","unknown","receipt_uncertain","Then we cannot depend upon its arrival. I would establish that before debating your release."),
    "i sent the note to the wrong person.":("reported","unknown","wrong_recipient","The wrong person? Then you have hardly put the matter before your host."),
    "i was mistaken; i never sent the note.":("reported","unknown","dispatch_retracted","Well, that alters the matter considerably. We cannot rely upon an answer to a note you did not send."),
    "my host has changed his mind and insists that i come.":("told","objected","consent_retracted","Then your host has reversed his decision. The disagreement is back with us, not settled by the earlier answer."),
    "i was mistaken; my host has agreed to release me.":("told","agreed","consent_corrected","Ah, that is a different account. If your host has released you, the engagement need not be kept merely for appearances."),
    "i misunderstood; my host only acknowledged my note.":("told","acknowledged","consent_downgraded","Precisely the distinction we must make. An acknowledgement is not a release, however politely worded."),
    "i am not sure my host agreed after all.":("told","unknown","consent_uncertain","Then I should not treat your release as settled. Find out what your host actually meant."),
    "i have written a letter withdrawing from the engagement.":("reported","unknown","letter_written","You have composed the letter. Have you actually dispatched it?"),
}
def correction(frame,raw):
    item=_CORRECTIONS.get(raw.casefold())
    if item is None:return None
    notice,response,stage,line=item
    if stage in ("receipt_retracted","receipt_uncertain") and frame.response not in ("acknowledged","agreed","objected"):return None
    if stage=="consent_retracted" and frame.response!="agreed":return None
    if stage in ("consent_downgraded","consent_uncertain") and frame.response!="agreed":return None
    if stage=="consent_corrected" and frame.response!="objected":return None
    if stage=="letter_written":return None # writing a second letter cannot erase prior evidence
    return Withdrawal(frame.event,notice,response),stage,line

class NoticeCorrectionVisit(NoticePhrasingVisit):
    def turn(self,text):
        raw=text.strip();binding=self._question_binding()
        pending=self._withdrawal;prior=self._obligation
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        result=None
        if pending and pending[0]==binding:
            result=correction(pending[1],raw)
        elif prior and prior[0]==binding and prior[1].promise=="accepted":
            if raw.casefold()=="i have written a letter withdrawing from the engagement.":
                frame=Withdrawal(prior[1].event,"reported","unknown")
                result=frame,"letter_written",_CORRECTIONS[raw.casefold()][3]
        if result is None:return reply,trace
        frame,stage,line=result
        self._obligation=None
        self.history[-1]=(raw,line)
        self._withdrawal=(self._question_binding(),frame)
        trace.update(route="notice_correction",superseded_route="repair",
                     retrieved=["notice_correction:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     withdrawal_notice=frame.notice,host_response=frame.response,
                     verified_fact=False,commitment_created=False)
        return line,trace
