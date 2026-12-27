"""Bounded notice semantics: visitor reports of dispatch, receipt and consent."""
from pach_obligation_withdrawal import ObligationWithdrawalVisit, Withdrawal
from pach_observation import _QUOTED

NOTICE_PHRASING="hybrid-integrated-notice-phrasing-offline"
_SENT={
 "i sent word that i must cancel.",
 "i sent my host a note saying i cannot attend.",
 "i wrote to my host explaining that i cannot attend.",
}
_CANCEL={"i have cancelled my engagement.","i cancelled my engagement."}
_RESPONSE={
 "my host received my note.":("acknowledged","So your note reached its destination. That is hardly the same thing as being released."),
 "my host says i need not come.":("agreed","Ah, then your host has excused you, by your account. No need to make an appearance merely for form."),
 "my host insists that i come.":("objected","Your host evidently has a different opinion. A note does not settle a dispute by magic."),
}
def notice_open(frame, raw):
    if frame.promise!="accepted":return None
    q=raw.casefold()
    if q in _SENT:
        return Withdrawal(frame.event,"sent"),"sent","You have sent word, then. Have you any reason to think your host received it?"
    if q in _CANCEL:
        return Withdrawal(frame.event,"reported"),"cancelled","You have withdrawn from an engagement, not simply declined an invitation. Have you informed your host?"
    return None

def notice_follow(frame, raw):
    q=raw.casefold()
    if q in _RESPONSE:
        state,line=_RESPONSE[q]
        return Withdrawal(frame.event,"told",state),"host_"+state,line
    if q in _SENT:
        if frame.response!="unknown":
            return frame,"notice_repeated","Yes, you have told me about the note. The reply is the point now."
        return Withdrawal(frame.event,"sent"),"sent","Very well, you sent word. Have you received a reply?"
    if q=="has my host received it?":
        if frame.response in ("acknowledged","agreed","objected"):
            line="On your own account, the message reached your host."
        else:
            line="You have not established that. Sending a note is no guarantee of its arrival."
        return frame,"receipt_question",line
    if q=="have i told my host?":
        line={"sent":"You tell me you sent word. Its arrival remains another matter.",
              "told":"You have reported informing your host.",
              "reported":"You have reported cancelling, not informing your host."}[frame.notice]
        return frame,"notice_question",line
    return None

class NoticePhrasingVisit(ObligationWithdrawalVisit):
    def turn(self,text):
        raw=text.strip()
        binding=self._question_binding()
        prior=self._obligation
        pending=self._withdrawal
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        if pending and pending[0]==binding:
            result=notice_follow(pending[1],raw)
        elif prior and prior[0]==binding:
            result=notice_open(prior[1],raw)
        else:result=None
        if result is None:return reply,trace
        frame,stage,line=result
        self._obligation=None
        self.history[-1]=(raw,line)
        self._withdrawal=(self._question_binding(),frame)
        trace.update(route="notice_phrasing",superseded_route="repair",
                     retrieved=["notice_phrasing:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     withdrawal_notice=frame.notice,host_response=frame.response,
                     verified_fact=False,commitment_created=False)
        return line,trace
