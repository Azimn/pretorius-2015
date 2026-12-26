"""Visitor-bound social judgment: separate beneficial outcome from motive."""
import re
from pach_supper import SupperVisit, select_edge
from pach_observation import _QUOTED

KINDNESS = "hybrid-integrated-kindness-offline"
EDGES = (
    ((None,), "opening", r"(?:A gentleman gave money to an old acquaintance and subsequently made certain that everybody heard about it|A gentleman gave an old acquaintance some money and made quite sure everyone knew)\.",
     "An act of charity with an audience. Was the money of any real use?"),
    (("opening",), "benefit", r"(?:It was a small sum, but it made a real difference to the recipient|It was not much money, but the recipient certainly benefited)\.",
     "Then the money was better employed than the gentleman's modesty. What did he expect in return?"),
    (("opening","benefit"), "motive", r"He wanted to be admired\. The recipient knew perfectly well why he had done it\.",
     "Admiration is a curious rate of interest. Did the recipient resent paying it?"),
    (("opening","benefit","motive"), "effect", r"The acquaintance was grateful, though rather embarrassed by the attention\.",
     "Gratitude need not oblige one to perform in public. The gentleman might have spared the recipient that."),
    (("opening","benefit","motive","effect"), "challenge", r"(?:I don't think a selfish motive entirely spoils a useful act|Surely a useful deed is not spoiled entirely by vanity)\.",
     "Nor do I. The benefit and the vanity are two separate quantities. I should not confuse one with the other."),
    (("benefit","motive","effect","challenge"), "close", r"It is an awkward business, judging other people's motives\.",
     "Quite. One can observe the deed without professing to have dissected the soul."),
)
RULES = tuple((prev,stage,re.compile(pattern,re.I),line) for prev,stage,pattern,line in EDGES)

class KindnessVisit(SupperVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._kindness_exchange=None

    def turn(self,text):
        raw=text.strip()
        binding=self._question_binding()
        pending,self._kindness_exchange=self._kindness_exchange,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        previous,origin=(pending[1],pending[2]) if pending and pending[0]==binding else (None,raw)
        edge=select_edge(RULES,previous,raw)
        if edge is None and previous is not None:
            edge=select_edge(RULES,None,raw)
            if edge is not None: origin=raw
        if edge is None:
            return reply,trace
        stage,line=edge
        self.history[-1]=(raw,line)
        if stage!="close":
            self._kindness_exchange=(self._question_binding(),stage,origin)
        trace.update(route="kindness",superseded_route="repair",retrieved=["kindness:"+stage],
                     covered=[0],unhandled=[],answer_kind=stage,origin=origin,
                     answer_source="visitor_statement",verified_fact=False,commitment_created=False)
        return line,trace
