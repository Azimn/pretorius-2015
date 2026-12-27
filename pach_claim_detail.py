"""Immediate evidence-detail response to an actually delivered source question."""
import re
from types import MappingProxyType
from pach_claim_source import ClaimSourceVisit, claim_source
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

CLAIM_DETAIL = "hybrid-integrated-claim-detail-offline"
_DETAILS = MappingProxyType({
    "discovery named for its sponsor": (
        r"he (?:saw|observed|noticed) the needle (?:move|deflect|tremble)",
        "needle_movement", "Movement of a needle is an observation; the attribution of a discovery is another matter. What did he deduce from it?"),
    "perfectly obedient experiment": (
        r"(?:both trials were recorded at the same temperature|the register records the same temperature for both trials|the two trials were (?:both )?at the same temperature)",
        "matched_temperature", "Temperature alone does not make two experiments identical. Consider what else might have varied."),
    "apprentice who talks back": (
        r"(?:there was a crack (?:at|along|in) the rim|the fault was a crack (?:at|along|in) the rim|a crack (?:at|along|in) the rim)",
        "rim_crack", "A crack at the rim deserves examination. An apprentice is not obliged to be wrong merely because he is an apprentice."),
    "discoveries made by amateurs": (
        r"(?:the (?:second|other) observer used (?:another|a separate|a different) instrument)",
        "separate_instrument", "Another instrument would be a promising precaution. I should still want to know whether the two instruments had the same fault."),
    "genteel coercion": (
        r"he (?:kept his rooms|retained his lodging|kept his lodging) for (?:three months|six weeks|two months|four weeks|one month)",
        "reported_duration", "A stay of that duration would count in his favour. It is the freedom to refuse afterwards that concerns me."),
    "tall tower as a place to work": (
        r"(?:they used (?:a pulley|a winch)|they raised it with (?:a pulley|a winch))",
        "lifting_method", "The stairs would have been spared that burden. I should prefer a sound hoist to a magnificent staircase."),
})
_PREFIX = {
    "reported_eyewitness": "On your testimony. ",
    "reported_document": "If the record is as you describe. ",
}

def claim_detail(raw, topic, source):
    """Return a reported detail class and original response, never a verified fact."""
    entry = _DETAILS.get(topic)
    if not entry or source not in _PREFIX or len(raw)>240 or not single_statement(raw):
        return None
    pattern,kind,line=entry
    if re.fullmatch(pattern,clean(raw),re.I):
        return kind,_PREFIX[source]+line
    return None

class ClaimDetailVisit(ClaimSourceVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._claim_detail=None

    def turn(self,text):
        raw=text.strip()
        previous=self._question_binding()
        pending,self._claim_detail=self._claim_detail,None
        reply,trace=super().turn(text)
        topic,source=trace.get("topic"),trace.get("reported_source")
        if trace.get("route")=="claim_source" and topic in _DETAILS and source in _PREFIX:
            if claim_source(raw,topic)==(source,reply):
                self._claim_detail=(self._question_binding(),topic,source,trace["visitor_claim"],raw)
        if not (pending and pending[0]==previous and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic,source,claim,source_statement=pending[1:]
        result=claim_detail(raw,topic,source)
        if result is None:
            return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="claim_detail",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":claim_detail:"+kind],covered=[0],unhandled=[],
                     basis_reply=previous[2][1],visitor_claim=claim,reported_source=source,
                     source_statement=source_statement,reported_detail=kind,detail_statement=raw,
                     claim_source="visitor_statement",verified_fact=False,document_inspected=False,
                     independence_verified=False,durable_preference=False,commitment_created=False,
                     assent_inferred=False)
        return line,trace
