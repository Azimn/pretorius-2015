"""Scoped correspondence judgment; no recommendation or letter is executed."""
import re
from pach_overdue_loan import OverdueLoanVisit
from pach_observation import _QUOTED

FLATTERING_LETTER = "hybrid-integrated-flattering-letter-offline"
OPEN = re.compile(r"I received a (?:rather )?flattering (?:letter|note) (?:this morning|today)\. (?:Unfortunately the writer wants something from me|The writer wants a favou?r)\.",re.I)
REQUEST = re.compile(r"He wants a (recommendation|testimonial)\.(?: He has praised work of mine that I suspect he has never read\.)?",re.I)
KNOWLEDGE = re.compile(r"I know his work only slightly\.(?: He is certainly an agreeable correspondent\.)?",re.I)
DOUBT = re.compile(r"The compliment was pleasant, but I do not quite trust it\.",re.I)
JUDGMENT = re.compile(r"Would you take the compliment seriously(?: in my circumstances)?\?",re.I)
CLOSE = re.compile(r"I may write a (?:very )?short reply\.",re.I)

class FlatteringLetterVisit(OverdueLoanVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._letter_exchange=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._letter_exchange=self._letter_exchange,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        origin=raw
        subject=None
        if OPEN.fullmatch(raw):
            stage="opening"
            line="How very convenient. What does the writer want of you?"
        elif pending and pending[0]==prior:
            _,stage,subject,origin=pending
            match=REQUEST.fullmatch(raw)
            if stage=="opening" and match:
                subject=match[1].lower()
                stage="request"
                line="A compliment is not a qualification. How well do you know his work?"
            elif stage=="request" and KNOWLEDGE.fullmatch(raw):
                stage="knowledge"
                line="Then you may commend his manners, if you like. His work is another matter entirely."
            elif stage=="knowledge" and (DOUBT.fullmatch(raw) or JUDGMENT.fullmatch(raw)):
                stage="judgment"
                line="Enjoy the compliment by all means. I should not allow it to purchase my opinion."
            elif stage in ("knowledge","judgment") and CLOSE.fullmatch(raw):
                stage="close"
                line="Brevity is admirable. Particularly when one has so little to certify."
            else:
                return reply,trace
        else:
            return reply,trace
        self.history[-1]=(raw,line)
        if stage!="close":
            self._letter_exchange=(self._question_binding(),stage,subject,origin)
        trace.update(route="flattering_letter",superseded_route="repair",
                     retrieved=["flattering_letter:"+stage],covered=[0],unhandled=[],
                     subject=subject,answer_kind=stage,origin=origin,
                     answer_source="visitor_statement",verified_fact=False,
                     commitment_created=False)
        return line,trace
