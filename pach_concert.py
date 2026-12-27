"""Bounded visitor-owned concert discussion. No witnessed event is asserted."""
import re
from pach_flattering_letter import FlatteringLetterVisit
from pach_observation import _QUOTED

CONCERT = "hybrid-integrated-concert-offline"
OPEN = re.compile(r"I heard a violinist (?:last evening|last night) who played beautifully until the last piece\. (?:Then everything went to pieces|Then something went wrong)\.", re.I)
DETAIL = re.compile(r"A string (?:broke|snapped)\. He (?:went on|continued) playing, though the audience began to laugh\.", re.I)
AUDIENCE = re.compile(r"Some laughed, others applauded him for finishing\. I thought the applause (?:a little |rather )?patronizing\.", re.I)
JUDGMENT = re.compile(r"He finished the piece\. I cannot decide whether I admired his persistence or wished he would stop\.",re.I)
CHALLENGE = re.compile(r"I thought the audience behaved rather badly(?:, actually)?\.",re.I)
CLOSE = re.compile(r"I shall think about that next time I attend a concert\.",re.I)

class ConcertVisit(FlatteringLetterVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._concert_exchange=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._concert_exchange=self._concert_exchange,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        origin=raw
        if OPEN.fullmatch(raw):
            stage="opening"
            line="How unfortunate. What happened in the last piece?"
        elif pending and pending[0]==prior:
            _,stage,origin=pending
            if stage=="opening" and DETAIL.fullmatch(raw):
                stage="detail"
                line="A broken string is an accident. Laughing at it is a choice. What did the rest of the audience do?"
            elif stage in ("opening","detail") and AUDIENCE.fullmatch(raw):
                stage="audience"
                line="Applause can be every bit as condescending as laughter. Was the remainder worth hearing?"
            elif stage in ("opening","detail","audience") and JUDGMENT.fullmatch(raw):
                stage="judgment"
                line="One can admire his courage without admiring the result. Persistence is no substitute for music."
            elif stage in ("detail","audience","judgment") and CHALLENGE.fullmatch(raw):
                stage="challenge"
                line="I daresay. It takes very little talent to criticize a man from the safety of a velvet seat."
            elif stage in ("judgment","challenge","audience") and CLOSE.fullmatch(raw):
                stage="close"
                line="Do. And applaud the performance, not the misfortune."
            else:
                return reply,trace
        else:
            return reply,trace
        self.history[-1]=(raw,line)
        if stage!="close":
            self._concert_exchange=(self._question_binding(),stage,origin)
        trace.update(route="concert",superseded_route="repair",retrieved=["concert:"+stage],
                     covered=[0],unhandled=[],answer_kind=stage,origin=origin,
                     answer_source="visitor_statement",verified_fact=False,commitment_created=False)
        return line,trace
