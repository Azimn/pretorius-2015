"""Allow an unresolved testimony discussion to stop without fabricating assent."""
import re
from pach_axis_correction import AxisCorrectionVisit
from pach_opinions500 import BANK

TESTIMONY_RELEASE="hybrid-integrated-testimony-release-offline"
# Bounded compositional stop/deferral grammar. No quoted or conditional clauses.
_PATTERNS=(
 r"(?:let us|let's|we can|can we) (?:leave|put|set) (?:the (?:question|matter|inquiry)|this (?:question|matter|inquiry)|it) (?:aside(?: for (?:now|the moment))?|for (?:now|the moment)|undecided|open)[.?]",
 r"(?:i would|i'd) (?:rather not discuss (?:that|this|it)(?: any ?more)?|prefer to leave (?:that|this|it) (?:undecided|open))[.]",
 r"(?:let us|let's|can we) talk about something else[.?]",
)
def is_release(raw):
    return any(re.fullmatch(p,raw,re.I) for p in _PATTERNS)

class TestimonyReleaseVisit(AxisCorrectionVisit):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self._testimony_release=None
    def turn(self,text):
        prior=self._question_binding()
        slot,self._testimony_release=self._testimony_release,None
        pair=self._two_axis
        revision=self._axis_revision
        raw=text.strip()
        reply,trace=super().turn(text)
        route=trace.get("route")
        if route=="two_axis_testimony":
            pair=self._two_axis
        elif route=="axis_correction":
            pair=self._axis_revision[1]
        elif route=="axis_correction_verification":
            pair=revision[1] if revision else None
        if route in ("two_axis_testimony","two_axis_verification","axis_correction","axis_correction_verification") and pair and self._valid_pair(pair):
            self._testimony_release=(self._question_binding(),pair,trace["topic"])
        if not(slot and slot[0]==prior and self._valid(prior) and self._valid_pair(slot[1])
               and route=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)
               and is_release(raw)):
            return reply,trace
        receipt,pair,topic=slot
        line="Very well. We need not settle it today. A question can remain open without occupying the entire evening."
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="testimony_release",superseded_route="repair",topic=topic,
            retrieved=[BANK[topic].id+":testimony_release"],covered=[0],unhandled=[],
            last_testimony_turn=receipt[1],release_requested=True,topic_released=True,
            question_resolved=False,assent_inferred=False,verified_fact=False,
            opinion_changed=False,world_state_changed=False,commitment_created=False,
            independence_verified=False,evidence_received=False)
        return line,trace
