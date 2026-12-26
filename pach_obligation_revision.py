"""A visitor's reported correction is not a decision made by the Doctor.

Reuse the adjacent, actually delivered social-obligation frame. Explicit
correction may supersede one report; intention never changes a promise.
No durable or externally verified commitment is created.
"""
import re
from pach_social_obligation import SocialObligationVisit, Frame, _EVENT
from pach_observation import _QUOTED

OBLIGATION_REVISION = "hybrid-integrated-obligation-revision-offline"
_PREFIX=r"(?:actually, |correction: |i misspoke\. |i was mistaken\. )"
_SCOPE=rf"(?: the invitation(?: to {_EVENT})?)?"
_ACCEPT=re.compile(rf"{_PREFIX}i (?:have|had) (?:already )?accepted{_SCOPE}(?: already)?\.",re.I)
_REFUSE=re.compile(rf"{_PREFIX}i (?:have not|had not|haven't|hadn't) accepted{_SCOPE}(?: yet)?\.",re.I)
_PROMISE=re.compile(rf"{_PREFIX}i (?P<neg>have not|haven't|had not|hadn't|have|had) (?:already )?promised (?:anything|to attend|to go)\.",re.I)
_INTENT={
    "i intend to withdraw my acceptance.":"withdraw",
    "i am thinking of withdrawing my acceptance.":"withdraw",
    "i am thinking of accepting.":"accept",
    "i intend to accept.":"accept",
}

def revision(frame,raw):
    q=raw.casefold()
    status=None
    for pat,value in ((_ACCEPT,"accepted"),(_REFUSE,"unaccepted")):
        m=pat.fullmatch(raw)
        if m:
            if m["event"] and m["event"].casefold()!=frame.event:return None
            status=value;break
    if status is None:
        m=_PROMISE.fullmatch(raw)
        if m:
            status="unaccepted" if m["neg"].casefold() in ("have not","haven't","had not","hadn't") else "accepted"
            # Positive 'promised anything' is unnatural and not a definite promise.
            if status=="accepted" and q.endswith("promised anything."):return None
    if status is not None:
        stage="confirmed" if status==frame.promise else "revised"
        line=("Ah. No promise, then. You are quite at liberty to refuse."
              if status=="unaccepted" else "Ah, you have given your word. That is quite a different matter.")
        if stage=="confirmed":
            line=("Quite. There is no promise to break." if status=="unaccepted"
                  else "Precisely. Your preference does not annul your promise.")
        return Frame(frame.event,status),stage,line
    intent=_INTENT.get(q)
    if intent=="withdraw" and frame.promise=="accepted":
        return frame,"intention","Thinking of withdrawing is not withdrawing. Tell your host before making other arrangements."
    if intent=="accept" and frame.promise=="unaccepted":
        return frame,"intention","Think it over by all means. Until you accept, there is no engagement."
    return None

class ObligationRevisionVisit(SocialObligationVisit):
    def turn(self,text):
        raw=text.strip();binding=self._question_binding();pending=self._obligation
        reply,trace=super().turn(text)
        if not (pending and pending[0]==binding and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)
                and not _QUOTED.search(raw)):
            return reply,trace
        result=revision(pending[1],raw)
        if result is None:return reply,trace
        frame,stage,line=result
        self.history[-1]=(raw,line)
        self._obligation=(self._question_binding(),frame)
        trace.update(route="obligation_revision",superseded_route="repair",
                     retrieved=["obligation_revision:"+stage],covered=[0],unhandled=[],
                     answer_kind=stage,answer_source="visitor_statement",
                     previous_promise_status=pending[1].promise,promise_status=frame.promise,
                     verified_fact=False,commitment_created=False)
        return line,trace
