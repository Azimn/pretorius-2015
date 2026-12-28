"""One-turn response to the missing evidential dimension just requested.

A visitor's report (including their own inspection or a document's alleged
contents) supplies a conversational claim, never an observed world event.
"""
import re
from types import MappingProxyType
from pach_judgment_uptake import JudgmentUptakeVisit
from pach_semantic_judgment import semantic_judgment
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

EVIDENCE_DETAIL="hybrid-integrated-evidence-detail-offline"
# Full utterance grammar per previously requested missing dimension.
# The third entry is an inspection claim without findings, the fourth
# an ancillary fact that does not establish that dimension.
_BANK=MappingProxyType({
 "discovery named for its sponsor":(
  r"he interpreted the deflection as (?:evidence|a sign) of a current",
  r"the dated notes (?:say|record) (?:that )?he interpreted the deflection as (?:evidence|a sign) of a current",
  r"i (?:examined|read) (?:his|the) dated notes myself",
  r"the notes were written in (?:blue|black) ink",
  "That is an interpretation, not merely a movement of the needle. The date and the author of the interpretation are still rather important.",
  "The fact that you have seen the notes is encouraging. It is what he wrote that I wish to know.",
  "Ink is hardly an interpretation of a scientific observation."),
 "perfectly obedient experiment":(
  r"the apparatus could register (?:either|both) result[s]?",
  r"the register (?:records|says) (?:that )?the apparatus could register (?:either|both) result[s]?",
  r"i (?:examined|inspected) the apparatus myself",
  r"the apparatus was painted (?:green|black|white)",
  "Then it was not designed solely to oblige its experimenter, at least in that respect. We still have the other conditions to account for.",
  "And could it register either result? An examination is useful only if it tells us something.",
  "I have no objection to the colour. It is the capacity of the apparatus that concerns me."),
 "apprentice who talks back":(
  r"the examination (?:revealed|disclosed) a crack at the rim before use",
  r"the register (?:records|says) (?:that )?the vessel was examined before use",
  r"i (?:examined|inspected) the vessel myself",
  r"the vessel was made in (?:birmingham|london)",
  "A crack before use is a useful observation. Its cause is still a question.",
  "Good. What did the examination disclose? I am not prepared to blame the apprentice for a defect.",
  "The manufacturer's address does not tell me whether the vessel was sound."),
 "discoveries made by amateurs":(
  r"the two instruments were (?:tested|calibrated) separately",
  r"the register (?:records|says) (?:that )?the two instruments were (?:tested|calibrated) separately",
  r"i (?:examined|inspected) the two instruments myself",
  r"the instruments were made of (?:brass|steel)",
  "Separate tests would remove one objection. We have yet to distinguish independent measurements from an agreement between the observers.",
  "Were they tested separately? What did the tests disclose?",
  "Brass is quite respectable. It is not, however, a test of independence."),
 "genteel coercion":(
  r"he lost his lodging the (?:week|month) after the refusal",
  r"the written account (?:records|says) (?:that )?he lost his lodging the (?:week|month) after the refusal",
  r"i (?:examined|read) the written account myself",
  r"the rooms were on the (?:second|third) floor",
  "There, you see, is a consequence worth examining. One must still ask why he lost the lodging, not merely when.",
  "What does the account say happened to his lodging after the refusal?",
  "The stairs are of little consequence to my inquiry. What was the price of refusing?"),
 "tall tower as a place to work":(
  r"the instrument was undamaged after the ascent",
  r"the register (?:records|says) (?:that )?the instrument was undamaged after the ascent",
  r"i (?:examined|inspected) the instrument after the ascent myself",
  r"the instrument was wrapped in (?:linen|cloth)",
  "An undamaged instrument would be a recommendation for the method. It remains to ascertain that it was indeed sound, not merely intact to the eye.",
  "And what did you find after the ascent? The instrument is of considerably more interest to me than the journey.",
  "Wrapping it was a precaution, certainly. It tells us very little about the condition in which it arrived."),
})
def evidence_detail(raw,topic):
    entry=_BANK.get(topic)
    if not entry or not isinstance(raw,str) or len(raw)>240 or not single_statement(raw):return None
    kinds=("reported_result","reported_document_content","reported_inspection","ancillary_detail")
    hits=[k for k,p in zip(kinds,entry[:4]) if re.fullmatch(p,clean(raw),re.I)]
    if len(hits)!=1:return None
    k=hits[0]
    if k=="reported_result":line="If that is so. "+entry[4]
    elif k=="reported_document_content":
        # The vessel document only reports examination, not a result.
        line="If the account is as you describe. "+(entry[5] if topic=="apprentice who talks back" else entry[4])
    elif k=="reported_inspection":line=entry[5]
    else:line=entry[6]
    return k,line

class EvidenceDetailVisit(JudgmentUptakeVisit):
    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending=self._judgment_uptake
        reply,trace=super().turn(text)
        if not (pending and pending[0]==prior and pending[4]=="further_evidence"
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):return reply,trace
        _,topic,source,detail,kind=pending
        # Check the exact delivered question/reply remains a valid witness.
        if semantic_judgment(prior[2][0],topic,source,detail)!=(kind,prior[2][1]):
            return reply,trace
        selected=evidence_detail(raw,topic)
        if selected is None:return reply,trace
        detail_kind,line=selected
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="evidence_detail",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":evidence_detail:"+detail_kind],covered=[0],unhandled=[],
                     basis_reply=prior[2][1],previous_reported_source=source,previous_detail=detail,
                     new_detail_kind=detail_kind,new_detail_statement=raw,claim_source="visitor_statement",
                     verified_fact=False,document_inspected=False,independence_verified=False,
                     durable_preference=False,commitment_created=False,assent_inferred=False,
                     evidence_received=False,opinion_changed=False,world_state_changed=False)
        return line,trace
