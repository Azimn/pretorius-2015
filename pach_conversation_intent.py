"""Repair an explicit correction of the purpose of a conversation.

An immediately delivered demand for a question or unsolicited advice is
the evidence. No new visitor belief, action, duty, or personality inference.
"""
import re
from pach import _FALLBACKS
from pach_invitation_limits import InvitationLimitsVisit
from pach_observation import _QUOTED

CONVERSATION_INTENT = "hybrid-integrated-conversation-intent-offline"
_ADVICE = "An invitation isn't a summons. Decline if you don't wish to go."
_DISCLOSURE = re.compile(r"(?:i (?:wasn't|was not) asking (?:a question|you a question)|i was only telling you about it|i meant to tell you, not ask you anything)[.!]?",re.I)
_NO_ADVICE = re.compile(r"(?:i (?:wasn't|was not) asking you to advise me|i had no wish for advice)[.!]?",re.I)
LINES={
    "disclosure": "Quite. I have mistaken a conversation for an examination. You needn't put it in the form of a question.",
    "advice": "Very well. I shall spare you my prescription. Whether you go is your own affair.",
}
def intent_response(raw, prior_kind):
    """Bounded full-input correction; no resolution of the underlying subject."""
    raw=raw.replace("’","'")
    if _QUOTED.search(raw):return None
    if prior_kind=="question" and _DISCLOSURE.fullmatch(raw):
        return "disclosure",LINES["disclosure"]
    if prior_kind=="advice" and _NO_ADVICE.fullmatch(raw):
        return "advice",LINES["advice"]
    return None

class ConversationIntentVisit(InvitationLimitsVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._intent_receipt=None
    def turn(self,text):
        prior=self._question_binding()
        pending,self._intent_receipt=self._intent_receipt,None
        raw=text.strip()
        reply,trace=super().turn(text)
        if not (trace.get("calls")==0 and self.history and self.history[-1]==(raw,reply)):
            return reply,trace
        if pending and pending[0]==prior and trace.get("route")=="repair":
            outcome=intent_response(raw,pending[1])
            if outcome:
                kind,line=outcome
                self.history[-1]=(raw,line)
                if kind=="advice":self._obligation=None
                trace.update(route="conversation_intent_"+kind,superseded_route="repair",
                             retrieved=["conversation_intent:"+kind],covered=[0],unhandled=[],
                             answer_source="visitor_statement",prior_reply=prior[2][1],
                             intent_corrected=True,subject_resolved=False,verified_fact=False,
                             commitment_created=False,physical_action=False)
                return line,trace
        if (trace.get("route")=="habit" and trace.get("retrieved")==["habit:obligation"] and reply==_ADVICE):
            self._intent_receipt=(self._question_binding(),"advice")
        elif (trace.get("route")=="repair" and reply in _FALLBACKS and "?" not in raw
              and not _QUOTED.search(raw) and re.match(r"^(?:i|my)\b",raw,re.I)
              and not intent_response(raw,"question") and not intent_response(raw,"advice")):
            self._intent_receipt=(self._question_binding(),"question")
        return reply,trace
