"""One contextual response to an explicitly volunteered valuation.

The corrected discourse purpose is a temporary social context, not a
relationship score. Original lines express the Doctor's own perspective.
No world fact, named preference or completed action is inferred.
"""
import re
from pach_conversation_intent import ConversationIntentVisit, LINES as INTENT_LINES
from pach_observation import _QUOTED

SOCIAL_VALUATION = "hybrid-integrated-social-valuation-offline"
# Whole utterance frames. Avoid other person's appraisal, quotes, negation,
# new subject matter, mixed clauses, hypothetical or question.
_DEGREE = r"(?:rather |quite |very |a little |most |particularly )?"
_FRAME = re.compile(
    rf"(?:i found it|it struck me as|it was) {_DEGREE}"
    r"(?P<quality>pleasant|agreeable|enjoyable|interesting|fascinating|amusing|"
    r"tedious|dull|tiresome|disappointing|a disappointment|a relief|a great relief|surprising)[.!]?",
    re.I)
_DIRECT = (
    (re.compile(r"i (?:enjoyed it|was pleased with it)[.!]?",re.I),"enjoyment"),
    (re.compile(r"i was surprised by it[.!]?",re.I),"surprise"),
)
_CATEGORIES = dict(pleasant="enjoyment",agreeable="enjoyment",enjoyable="enjoyment",
                   interesting="interest",fascinating="interest",amusing="amusement",
                   tedious="tedium",dull="tedium",tiresome="tedium",
                   disappointing="disappointment",**{"a disappointment":"disappointment",
                   "a relief":"relief","a great relief":"relief"},surprising="surprise")
LINES = {
    "enjoyment": "Then it was time well spent, by your reckoning. The clock is not the only judge of an afternoon.",
    "interest": "Ah, that is more to the point. There's much to be said for anything that arrests one's attention.",
    "amusement": "A little amusement is no bad return. One isn't obliged to be solemn merely to be respectable.",
    "tedium": "A very long hour can occupy precisely sixty minutes. One needn't pretend otherwise.",
    "disappointment": "An unfortunate return on one's expectations. Expectation is a most extravagant habit.",
    "relief": "Ah, a relief. Not all pleasures consist in acquiring something; some consist in being rid of it.",
    "surprise": "The unexpected part of an affair is sometimes the only part worth recounting.",
}

def valuation_response(raw):
    if _QUOTED.search(raw): return None
    for pattern,category in _DIRECT:
        if pattern.fullmatch(raw): return category,LINES[category]
    match=_FRAME.fullmatch(raw)
    if match:
        category=_CATEGORIES[match["quality"].lower()]
        return category,LINES[category]
    return None

class SocialValuationVisit(ConversationIntentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._social_valuation=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._social_valuation=self._social_valuation,None
        raw=text.strip()
        reply,trace=super().turn(text)
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        if (trace.get("route")=="conversation_intent_disclosure" and
                reply==INTENT_LINES["disclosure"] and len(self.history)>=2):
            self._social_valuation=(self._question_binding(),self.history[-2])
            return reply,trace
        if not (pending and prior==pending[0] and len(self.history)>=3
                and self.history[-3]==pending[1] and trace.get("route")=="repair"):
            return reply,trace
        outcome=valuation_response(raw)
        if not outcome:return reply,trace
        category,line=outcome
        self.history[-1]=(raw,line)
        self._intent_receipt=None  # parent staged a question which was never delivered.
        trace.update(route="social_valuation",superseded_route="repair",
                     retrieved=["social_valuation:"+category],covered=[0],unhandled=[],
                     valuation=category,original_disclosure=pending[1][0],
                     answer_source="visitor_statement",verified_fact=False,
                     relationship_changed=False,commitment_created=False,physical_action=False)
        return line,trace
