"""Opt-in contextual clock evidence: preserve observation, distinguish cause."""
import re
from pach_discovery_judgment import DiscoveryJudgmentVisit
from pach_observation import _QUOTED

CLOCK_POSITION = "hybrid-integrated-clock-position-offline"
_OPEN = r"My (?:hall|mantel|wall) clock stops whenever I move it onto a particular shelf\. On the mantel it works perfectly[.!]?"
_CAUSE = r"I cannot tell whether the shelf or the clock is at fault[.!]?"
_MOVES = {
    "detail": r"It stops within a minute\. The shelf appears level to my eye[.!]?",
    "rotation": r"I tried turning it around on the shelf, and it ran for an hour[.!]?",
    "position": r"It seems that the position matters, at least[.!]?",
    "uncertain": r"I(?:'m| am) not sure I can tell you more about that[.!]?",
    "close": r"I shall have the clockmaker look at it[.!]?",
}
_ALLOWED = {
    "opening": ("detail", "rotation", "position", "close"),
    "cause": ("detail", "rotation", "position", "close"),
    "detail": ("rotation", "position", "uncertain", "close"),
    "rotation": ("position", "uncertain", "close"),
    "position": ("uncertain", "close"),
    "uncertain": ("close",),
}
LINES = {
    "detail": "To the eye, indeed. An uneven beat need not be apparent from the shelf. Does the clock behave differently when turned on it?",
    "rotation": "An hour instead of a minute is an interesting difference. Turning it has changed the orientation, not settled what is faulty. I should want to know whether it happens twice.",
    "position": "Indeed. The position is an observation, not yet an explanation. An uneven case or a fault within the movement might account for it. I wouldn't convict the shelf just yet.",
    "uncertain": "Then we shall leave the clock and the shelf under equal suspicion. There is no necessity to invent an explanation tonight.",
    "close": "A sensible course. Tell him precisely what happens on the shelf and on the mantel. The contrast is rather more useful than a diagnosis of our own invention.",
}

def clock_move(raw, stage):
    if _QUOTED.search(raw):
        return None
    for move in _ALLOWED.get(stage, ()):
        if re.fullmatch(_MOVES[move], raw, re.I):
            return move
    return None

class ClockPositionVisit(DiscoveryJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._clock_exchange=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._clock_exchange=self._clock_exchange,None
        raw=text.strip().replace("’","'")
        reply,trace=super().turn(text)
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(text.strip(),reply):
            return reply,trace
        route=trace.get("route")
        if route=="observation" and not _QUOTED.search(raw) and re.fullmatch(_OPEN,raw,re.I):
            self._clock_exchange=(self._question_binding(),"opening",text.strip())
            return reply,trace
        if not pending or pending[0]!=prior:
            return reply,trace
        _,last,origin=pending
        if route=="observation" and last=="opening" and re.fullmatch(_CAUSE,raw,re.I):
            self._clock_exchange=(self._question_binding(),"cause",origin)
            return reply,trace
        if route!="repair":
            return reply,trace
        stage=clock_move(raw,last)
        if stage is None:
            return reply,trace
        line=LINES[stage]
        self.history[-1]=(text.strip(),line)
        if stage!="close":
            self._clock_exchange=(self._question_binding(),stage,origin)
        trace.update(route="clock_position_"+stage,superseded_route="repair",
                     retrieved=["clock_position:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,
                     verified_fact=False,verified_cause=False,experiment_performed=False,
                     commitment_created=False,physical_action=False)
        return line,trace
