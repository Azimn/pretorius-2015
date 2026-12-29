"""Bounded non-interrogative topic continuity for a corrected disclosure.

Carry an actual delivered visitor event and the corrected purpose through
appraisal and one elaboration. Release the topic on an explicit closure,
or any unsupported/new move. Never infer independent facts or actions.
"""
import re
from pach_social_valuation import SocialValuationVisit
from pach_observation import _QUOTED

DISCLOSURE_CONTINUITY = "hybrid-integrated-disclosure-continuity-offline"
_RULES = {
    "novel": re.compile(r"i had (?:never|not) (?:done|tried) (?:it|that) before[.!]?", re.I),
    "routine": re.compile(r"i (?:do|try) (?:it|that) every (?:day|week|month|year)[.!]?", re.I),
    "expectation": re.compile(r"it was (?:not|nothing like) what i expected[.!]?", re.I),
    "closure": re.compile(r"(?:let(?: us|'s) leave (?:the (?:matter|subject)|that)(?: there| then)?|let us talk of something else|i think we have said enough about that|enough of that for now|shall we leave that subject)[.!?]?", re.I),
}
LINES = {
    "novel": "A first encounter, then. One can hardly be expected to form a settled opinion at the first attempt.",
    "routine": "Ah, a regular occupation. Familiarity is apt to wear the novelty off anything.",
    "expectation": "A discrepancy between expectation and experience! The latter is the more interesting evidence.",
    "closure": "Very well. We needn't make a ceremony of putting it aside.",
}

def disclosure_move(raw):
    raw=raw.replace("’","'")
    if _QUOTED.search(raw):return None
    return next((k for k,p in _RULES.items() if p.fullmatch(raw)),None)

class DisclosureContinuityVisit(SocialValuationVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._disclosure_topic=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._disclosure_topic=self._disclosure_topic,None
        raw=text.strip()
        reply,trace=super().turn(text)
        if not (trace.get("calls")==0 and self.history and self.history[-1]==(raw,reply)):
            return reply,trace
        if trace.get("route")=="conversation_intent_disclosure" and len(self.history)>=2:
            self._disclosure_topic=(self._question_binding(),len(self.history)-2,self.history[-2],"corrected")
            return reply,trace
        if not (pending and pending[0]==prior and len(self.history)>pending[1]
                and self.history[pending[1]]==pending[2]):
            return reply,trace
        stage=pending[3]
        if trace.get("route")=="social_valuation" and stage=="corrected":
            self._disclosure_topic=(self._question_binding(),pending[1],pending[2],"appraised")
            return reply,trace
        if trace.get("route")!="repair":
            return reply,trace
        move=disclosure_move(raw)
        if move is None or (move!="closure" and stage!="appraised"):
            return reply,trace
        line=LINES[move]
        self.history[-1]=(raw,line)
        self._intent_receipt=None
        self._social_valuation=None
        if move!="closure":
            self._disclosure_topic=(self._question_binding(),pending[1],pending[2],"elaborated")
        trace.update(route="disclosure_continuity",superseded_route="repair",
                     retrieved=["disclosure_continuity:"+move],covered=[0],unhandled=[],
                     original_disclosure=pending[2][0],discourse_move=move,
                     discussion_closed=move=="closure",answer_source="visitor_statement",
                     verified_fact=False,relationship_changed=False,commitment_created=False,physical_action=False)
        return line,trace
