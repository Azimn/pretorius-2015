"""An opt-in, source-bound comparison of sensation versus preference.
No sensory measurements, world facts, or personal tastes are invented.
"""
import re
from pach_privacy_closure import PrivacyClosureVisit
from pach_observation import _QUOTED

SENSORY_COMPARISON = "hybrid-integrated-sensory-comparison-offline"
INTRO = r"i (?:am told|have heard) that "
UNCERTAIN = r"\. i (?:have never been able to decide|cannot decide)[.!]?"
# Each row identifies one comparison and the possible reported confound.
# Shared lifecycle, rather than independent topic-state machines.
DOMAINS = {
    "cup": (
        r"tea tastes different in a china cup than in (?:a thick|an) earthenware one",
        r"the tea came from the same pot\. both cups were clean[.!]?",
        r"the thicker cup seemed to keep the tea warm longer\. i did not measure it[.!]?",
        r"i prefer the (?:china|earthenware) cup, but i cannot say that it is the taste i prefer[.!]?",
        "Before we credit the cup, did both cups have tea from the same pot?",
        "That helps. Was the tea at the same temperature when you tasted it?",
        "Then warmth is a possibility, not a measurement. Compare the two at the same temperature before blaming the china.",
        "One may like the cup without liking the taste any better. It is the taste that needs a comparison."
    ),
    "paper": (
        r"ink looks darker on smooth paper than on rough paper",
        r"the ink came from the same bottle\. both specimens were dry[.!]?",
        r"the ink seemed darker on the (?:rough|smooth) paper\. i did not measure it[.!]?",
        r"i prefer the (?:smooth|rough) paper, but i cannot say that it is the (?:colour|color) i prefer[.!]?",
        "Before blaming the paper, did both samples have ink from the same bottle?",
        "Good. Compare them under the same light. Did the colour appear any different?",
        "An appearance, not a measurement. Inspect comparable marks under the same light before attributing the difference to the paper.",
        "A preference for the paper is not yet a judgment of the colour."
    ),
    "room": (
        r"a voice sounds clearer in a bare room than in a furnished room",
        r"the same person spoke\. both rooms were quiet[.!]?",
        r"the voice seemed clearer in the (?:bare|furnished) room\. i did not measure it[.!]?",
        r"i prefer the (?:bare|furnished) room, but i cannot say that it is the sound i prefer[.!]?",
        "Before blaming the furnishings, did the same person speak in both rooms?",
        "Good. Keep the speaker and distance alike. Did the voice sound clearer in either room?",
        "That is a useful impression, not a measurement. Compare at the same distance before assigning the difference to the room.",
        "You may prefer the room independently of the sound. The two judgments needn't coincide."
    ),
}

def comparison_move(raw, domain=None, stage=None):
    raw=raw.replace("’","'")
    if _QUOTED.search(raw):
        return None
    if domain is None:
        for key, data in DOMAINS.items():
            if re.fullmatch(INTRO+data[0]+UNCERTAIN,raw,re.I):
                return key,"opening",data[4]
        return None
    data=DOMAINS[domain]
    if stage=="opening":
        if re.fullmatch(data[1],raw,re.I):
            return domain,"reported_control",data[5]
        if re.fullmatch(data[3],raw,re.I):
            return domain,"preference",data[7]
    if stage=="reported_control" and re.fullmatch(data[2],raw,re.I):
        return domain,"unmeasured_result",data[6]
    if stage=="preference" and domain=="cup" and re.fullmatch(r"i think i shall simply enjoy my tea[.!]?",raw,re.I):
        return domain,"closure","By all means. It needn't become an experiment."
    return None

class SensoryComparisonVisit(PrivacyClosureVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._comparison_receipt=None

    def turn(self,text):
        pending,self._comparison_receipt=self._comparison_receipt,None
        prior=self._question_binding()
        raw=text.strip()
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        matched=comparison_move(raw)
        if not matched and pending and pending[0]==prior:
            matched=comparison_move(raw,pending[1],pending[2])
        if not matched:
            return reply,trace
        domain,stage,line=matched
        self.history[-1]=(raw,line)
        trace.update(route="sensory_comparison_"+stage,superseded_route="repair",
                     retrieved=["sensory_comparison:"+domain+":"+stage],covered=[0],
                     unhandled=[],answer_source="visitor_report",comparison_domain=domain,
                     verified_fact=False,cause_confirmed=False,measurement_verified=False,
                     commitment_created=False,physical_action=False)
        if stage in ("opening","reported_control","preference"):
            self._comparison_receipt=(self._question_binding(),domain,stage)
        return line,trace
