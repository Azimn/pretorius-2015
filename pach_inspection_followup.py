"""Consume an actual visitor's reply to the Doctor's inspection question.

A reported finding, counterfinding, or inability to establish a result is
not verification. Context comes from the delivered question in this actor's
visit. No world actions or durable belief changes are authorized here.
"""
import re
from types import MappingProxyType
from pach_evidence_detail import EvidenceDetailVisit,evidence_detail
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

INSPECTION_FOLLOWUP="hybrid-integrated-inspection-followup-offline"
# Each row supplies only the next missing dimension, not a new fact.
_BANK=MappingProxyType({
 "discovery named for its sponsor":(
  r"he interpreted the deflection as (?:a fault|an error) in the needle",
  r"i could not determine what he meant by the deflection",
  "A current, then, was his interpretation. Who wrote it down and when? That is a rather different matter from the name on the apparatus.",
  "A defect in the needle would be an entirely different interpretation. I should want the date and the writer before drawing a conclusion.",
  "Then we have a movement of the needle and no established interpretation of it. Leave the distinction intact."),
 "perfectly obedient experiment":(
  r"the apparatus could register only one result",
  r"i could not determine whether it could register (?:either|both) result[s]?",
  "If it could report either result, that is a point in its favour. I should still want to know what the experimenter could alter.",
  "If it could show only one result, I should call it a demonstration, not a fair experiment.",
  "A pity. We must not assume an apparatus is impartial merely because it looks impressive."),
 "apprentice who talks back":(
  r"the examination (?:revealed|disclosed) no crack before use",
  r"i could not determine whether the vessel was sound",
  "A defect before use, if correctly reported. It would be absurd to charge the apprentice with the crack on that account alone.",
  "If it appeared sound before use, the next question is what happened during the experiment. Do not hang the apprentice on that alone.",
  "Then the apprentice's share in the accident remains an open question."),
 "discoveries made by amateurs":(
  r"the two instruments were (?:tested|calibrated) together",
  r"i could not determine whether the instruments were (?:tested|calibrated) separately",
  "Separate tests, then, if your report is correct. The agreement of truly independent readings would be the interesting part.",
  "Tested together? Then I should hesitate to call the two results independent.",
  "We have not found out whether there were two independent measurements. Titles and enthusiasm will not settle it."),
 "genteel coercion":(
  r"he (?:retained|kept) his lodging after the refusal",
  r"i could not determine what happened to his lodging",
  "The loss of his lodging would be a rather tangible consequence. Whether the refusal caused it is another question.",
  "Kept his lodging, did he? That removes one alleged consequence, not necessarily the possibility of pressure.",
  "Then we cannot tell from this account whether refusing cost him anything."),
 "tall tower as a place to work":(
  r"the instrument was damaged during the ascent",
  r"i could not determine whether the instrument was sound",
  "If it came up undamaged, the arrangement has one thing to recommend it. I should still test the instrument before trusting its readings.",
  "Then the ingenuity of the hoist is of little consolation. I should want to know what was damaged.",
  "Without knowing its condition, I shall reserve judgment on the arrangement."),
})

def inspection_result(raw,topic):
    entry=_BANK.get(topic)
    if not entry or not isinstance(raw,str) or len(raw)>240 or not single_statement(raw):return None
    old=evidence_detail(raw,topic)
    if old and old[0]=="reported_result":
        return "reported_finding",entry[2]
    if old and old[0]=="reported_document_content":
        if topic=="apprentice who talks back":
            return "incomplete_document","That tells me the vessel was examined, not what the examination disclosed."
        return "reported_document_finding","If the account is as you describe. "+entry[2]
    normalized=clean(raw)
    hits=[(kind,line) for kind,pattern,line in (
        ("reported_counterfinding",entry[0],entry[3]),
        ("unresolved_inspection",entry[1],entry[4])) if re.fullmatch(pattern,normalized,re.I)]
    return hits[0] if len(hits)==1 else None

class InspectionFollowupVisit(EvidenceDetailVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._inspection_pending=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._inspection_pending=self._inspection_pending,None
        reply,trace=super().turn(text)
        if (trace.get("route")=="evidence_detail" and trace.get("new_detail_kind")=="reported_inspection"
            and evidence_detail(raw,trace.get("topic"))==("reported_inspection",reply)):
            self._inspection_pending=(self._question_binding(),trace["topic"],raw,
                                      trace["previous_reported_source"],trace["previous_detail"])
        if not (pending and pending[0]==prior and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        _,topic,inspection,source,detail=pending
        if evidence_detail(inspection,topic)!=("reported_inspection",prior[2][1]):
            return reply,trace
        selected=inspection_result(raw,topic)
        if selected is None:return reply,trace
        kind,line=selected
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="inspection_followup",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":inspection_followup:"+kind],covered=[0],unhandled=[],
                     basis_reply=prior[2][1],reported_inspection=inspection,
                     previous_reported_source=source,previous_detail=detail,
                     finding_kind=kind,finding_statement=raw,claim_source="visitor_statement",
                     verified_fact=False,document_inspected=False,independence_verified=False,
                     durable_preference=False,commitment_created=False,assent_inferred=False,
                     evidence_received=False,opinion_changed=False,world_state_changed=False)
        return line,trace
