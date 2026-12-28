"""One-turn uptake of an actually delivered evidential judgment.

A plan to look, a refusal, an inability and a claim to possess material
are separate conversational acts, none of which verifies the material.
"""
import re
from pach_semantic_judgment import SemanticJudgmentVisit, semantic_judgment
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

JUDGMENT_UPTAKE = "hybrid-integrated-judgment-uptake-offline"
_OBJECT = r"(?:that|the) (?:information|evidence|proof)"
_PATTERNS = (
    ("intention", rf"i (?:shall|will) (?:look for|seek|try to obtain) {_OBJECT}"),
    ("unavailable", rf"i (?:cannot|can not) (?:find|obtain) {_OBJECT}"),
    ("declined", r"i (?:shall|will) not (?:investigate|pursue) (?:that|this) further"),
    ("reported_possession", rf"i (?:already )?have {_OBJECT}"),
)
_LINES = {
    "intention": "By all means. An intention to look for evidence is not quite the same thing as finding it.",
    "unavailable": "A pity. We shall have to leave that question unsettled, then.",
    "declined": "Very well. I shall not pretend the question has been settled merely because we have finished discussing it.",
    "reported_possession": "Indeed? It is the contents that interest me, not the possession of the evidence.",
}

def uptake_intent(raw):
    if not isinstance(raw,str) or len(raw)>180 or not single_statement(raw):
        return None
    matches=[kind for kind,expr in _PATTERNS if re.fullmatch(expr,clean(raw),re.I)]
    return matches[0] if len(matches)==1 else None

class JudgmentUptakeVisit(SemanticJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._judgment_uptake=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._judgment_uptake=self._judgment_uptake,None
        reply,trace=super().turn(text)
        if trace.get("route")=="detail_judgment":
            topic,source,detail=(trace.get(k) for k in ("topic","reported_source","detail_statement"))
            if semantic_judgment(raw,topic,source,detail)==(trace.get("judgment_kind"),reply):
                self._judgment_uptake=(self._question_binding(),topic,source,detail,trace["judgment_kind"])
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        kind=uptake_intent(raw)
        if kind is None:
            return reply,trace
        _,topic,source,detail,judgment=pending
        line=_LINES[kind]
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="judgment_uptake",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":judgment_uptake:"+kind],covered=[0],unhandled=[],
                     basis_reply=prior[2][1],reported_source=source,detail_statement=detail,
                     judgment_kind=judgment,uptake_kind=kind,uptake_statement=raw,
                     claim_source="visitor_statement",verified_fact=False,document_inspected=False,
                     independence_verified=False,durable_preference=False,commitment_created=False,
                     assent_inferred=False,evidence_received=False)
        return line,trace
