"""Judgment on a reported detail, conditional on the previous delivered response."""
import re
from types import MappingProxyType
from pach_claim_detail import ClaimDetailVisit, claim_detail
from pach_motive_reciprocal import single_question
from pach_observation import clean
from pach_opinions500 import BANK

DETAIL_JUDGMENT="hybrid-integrated-detail-judgment-offline"
# Evidence requirements, not facts or unperformed actions.
_LINES=MappingProxyType({
    "discovery named for its sponsor": (
        "Not quite. The needle moved, according to your account; it remains to distinguish the observation from the discovery.",
        "The observer's own interpretation and the dated notes. I should like to know who understood the significance of that movement."),
    "perfectly obedient experiment": (
        "Hardly. One matching condition does not dispose of every other condition.",
        "The remaining conditions, and whether the apparatus could register either result. A thermometer is not an entire laboratory."),
    "apprentice who talks back": (
        "It would justify taking the apprentice seriously, certainly. It would not establish the cause of the fault.",
        "An examination of the vessel, preferably before anyone attempts to use it. I should like to distinguish a defect from a suspicion."),
    "discoveries made by amateurs": (
        "It is a step in the right direction. Two instruments are not necessarily two independent observations.",
        "Whether the instruments were tested separately and whether the observers reached their conclusions independently."),
    "genteel coercion": (
        "It helps, but the interval does not tell us whether the refusal had a price afterwards.",
        "What happened to his lodging and his other arrangements after the refusal. A temporary reprieve is not quite freedom."),
    "tall tower as a place to work": (
        "It answers the question of ascent in part. It does not yet tell me whether the instrument arrived unharmed.",
        "Whether the instrument remained sound after the ascent. I am interested in the apparatus, not merely the ingenuity of the lift."),
})
_SETTLE=re.compile(r"(?:does that settle the matter|is that enough to convince you)",re.I)
_MORE=re.compile(r"(?:what remains to be established|what further evidence would you require)",re.I)

def detail_judgment(raw,topic,source,detail):
    """Return disposition and original dialogue only for a supported report."""
    if topic not in _LINES or not single_question(raw) or len(raw)>180:
        return None
    # Confirm that this is the actual recognised detail, not arbitrary state.
    if not isinstance(detail,str) or claim_detail(detail,topic,source) is None:
        return None
    if _SETTLE.fullmatch(clean(raw)):
        return "insufficient",_LINES[topic][0]
    if _MORE.fullmatch(clean(raw)):
        return "further_evidence",_LINES[topic][1]
    return None

class DetailJudgmentVisit(ClaimDetailVisit):
    select_judgment=staticmethod(detail_judgment)
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._detail_judgment=None

    def turn(self,text):
        raw=text.strip()
        previous=self._question_binding()
        pending,self._detail_judgment=self._detail_judgment,None
        reply,trace=super().turn(text)
        topic,source=trace.get("topic"),trace.get("reported_source")
        if trace.get("route")=="claim_detail":
            if claim_detail(raw,topic,source)==(trace.get("reported_detail"),reply):
                self._detail_judgment=(self._question_binding(),topic,source,trace["visitor_claim"],trace["source_statement"],raw)
        if not (pending and pending[0]==previous and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic,source,claim,source_statement,detail=pending[1:]
        result=self.select_judgment(raw,topic,source,detail)
        if result is None:return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="detail_judgment",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":detail_judgment:"+kind],covered=[0],unhandled=[],
                     basis_reply=previous[2][1],visitor_claim=claim,reported_source=source,
                     source_statement=source_statement,detail_statement=detail,
                     judgment_kind=kind,claim_source="visitor_statement",verified_fact=False,
                     document_inspected=False,independence_verified=False,
                     durable_preference=False,commitment_created=False,assent_inferred=False)
        return line,trace
