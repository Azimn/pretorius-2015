"""Immediate source attribution for a counterclaim; never promotion to fact."""
import re
from types import MappingProxyType
from pach_claim_structure import ClaimStructureVisit, structured_claim
from pach_counterexample import counterexample
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

CLAIM_SOURCE = "hybrid-integrated-claim-source-offline"
_SOURCES = (
    ("reported_eyewitness", re.compile(r"i (?:saw|observed|witnessed) it (?:myself|with my own eyes)",re.I),
     "Ah, your own account, then."),
    ("reported_document", re.compile(r"i (?:read|found) it in (?:the laboratory register|the notebook|the written account)",re.I),
     "A written account is a useful beginning, but I have not examined it."),
    ("reported_hearsay", re.compile(r"i was told (?:by a witness|by the observer)|a witness told me",re.I),
     "Then let us hear from the witness; I would rather not conduct an inquiry by relay."),
    ("source_unknown", re.compile(r"i (?:do not|don't) know (?:where the account came from|who first reported it)",re.I),
     "Then I should reserve judgment. An account without an origin is a rather frail foundation."),
)
QUESTIONS = MappingProxyType({
    "discovery named for its sponsor":"What did the sponsor actually observe?",
    "perfectly obedient experiment":"Were the conditions of the two trials recorded?",
    "apprentice who talks back":"What was the nature of the fault?",
    "discoveries made by amateurs":"How was the second observation made?",
    "genteel coercion":"How long did he retain the rooms after refusing?",
    "tall tower as a place to work":"How did they manage the ascent?",
})

def claim_source(raw,topic):
    if topic not in QUESTIONS or len(raw)>240 or not single_statement(raw):return None
    for kind,pattern,line in _SOURCES:
        if pattern.fullmatch(clean(raw)):
            if kind in ("reported_eyewitness","reported_document"):line+=" "+QUESTIONS[topic]
            return kind,line
    return None

class ClaimSourceVisit(ClaimStructureVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._claim_source=None

    def turn(self,text):
        raw=text.strip()
        previous=self._question_binding()
        pending,self._claim_source=self._claim_source,None
        reply,trace=super().turn(text)
        topic=trace.get("topic")
        if trace.get("route") in ("counterexample","structured_claim") and topic in QUESTIONS:
            # Only the public response to the exact asserted proposition is an affordance.
            if reply==(counterexample(raw,topic) or structured_claim(raw,topic)):
                self._claim_source=(self._question_binding(),topic,raw)
        if not (pending and pending[0]==previous and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic,claim=pending[1:]
        result=claim_source(raw,topic)
        if result is None:return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="claim_source",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":claim_source:"+kind],covered=[0],unhandled=[],
                     basis_reply=previous[2][1],visitor_claim=claim,reported_source=kind,
                     source_statement=raw,claim_source="visitor_statement",
                     verified_fact=False,document_inspected=False,
                     independence_verified=False,durable_preference=False,
                     commitment_created=False,assent_inferred=False)
        return line,trace
