"""Opt-in scientific judgment: distinction between a result and its discoverer's motives."""
import re
from pach_glass_judgment import GlassJudgmentVisit
from pach_observation import _QUOTED

DISCOVERY_JUDGMENT = "hybrid-integrated-discovery-judgment-offline"
_REPORT = r"A young (man|woman) in our (?:department|laboratory) has made a discovery which I suspect (he|she) (?:values|prizes) chiefly because it has (?:annoyed|irritated) (his|her) superior[.!]?"
_DETAIL = r"The result contradicts a fairly old account of the experiment[.!]?"
_WITNESSES = r"Two other people have seen the effect, though they disagree about the explanation[.!]?"
_VALUE = r"The result may be valuable regardless of (his|her) reasons for pursuing it[.!]?"
_CHALLENGE = r"(His|Her) superior is rather more concerned with the young (man's|woman's) manner than with (his|her) result[.!]?"
_CLOSE = r"I hope somebody will examine the evidence properly[.!]?"
_UNCERTAIN = r"I(?:'m| am) not sure I can tell you more about that[.!]?"
_ACTOR = {"he":("man","his"),"she":("woman","her")}

def discovery_opening(raw):
    if _QUOTED.search(raw):
        return None
    m = re.fullmatch(_REPORT,raw,re.I)
    if m:
        noun,actor,possessive=(x.lower() for x in m.groups())
        if (noun,possessive)==_ACTOR[actor]:
            return actor
    return None

def discovery_move(raw,stage,actor):
    if _QUOTED.search(raw):
        return None
    noun,possessive=_ACTOR[actor]
    if re.fullmatch(_CLOSE,raw,re.I):
        return "close"
    if stage!="uncertain" and re.fullmatch(_UNCERTAIN,raw,re.I):
        return "uncertain"
    if stage=="opening" and re.fullmatch(_DETAIL,raw,re.I):
        return "detail"
    if stage in ("opening","detail","value") and re.fullmatch(_WITNESSES,raw,re.I):
        return "witnesses"
    if stage in ("opening","detail","witnesses"):
        m=re.fullmatch(_VALUE,raw,re.I)
        if m and m[1].lower()==possessive:
            return "value"
    if stage in ("opening","detail","value","witnesses"):
        m=re.fullmatch(_CHALLENGE,raw,re.I)
        if m and tuple(x.lower() for x in m.groups())==(possessive,noun+"'s",possessive):
            return "challenge"
    return None

LINES={
    "opening":"Annoying one's superior may be an agreeable incidental pleasure. I shouldn't mistake it for a scientific discovery. What is the result?",
    "detail":"An old account has no special right to obedience. The discovery must earn its distinction by evidence, not merely by contradicting a respectable predecessor. Has anyone else seen the effect?",
    "witnesses":"That is more interesting. Agreement about the effect is not agreement about its cause. Did the other two examine it separately?",
    "value":"Precisely. A disagreeable motive is not a disproof, any more than a noble motive is proof. It is the result that interests me.",
    "challenge":"How very scholarly of the superior. One might examine the work first and leave the question of manners for the drawing room.",
    "uncertain":"Then let us leave both the discoverer's intentions and the merits of the result undecided for the present.",
    "close":"A sensible wish. The evidence must endure examination, whichever party has the ruffled dignity.",
}
class DiscoveryJudgmentVisit(GlassJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._discovery_exchange=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._discovery_exchange=self._discovery_exchange,None
        raw=text.strip().replace("’","'")
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(text.strip(),reply)):
            return reply,trace
        actor=discovery_opening(raw)
        if actor:
            stage,origin="opening",text.strip()
        elif pending and pending[0]==prior:
            _,actor,last,origin=pending
            stage=discovery_move(raw,last,actor)
            if stage is None:return reply,trace
        else:return reply,trace
        line=LINES[stage]
        self.history[-1]=(text.strip(),line)
        if stage!="close":
            self._discovery_exchange=(self._question_binding(),actor,stage,origin)
        trace.update(route="discovery_judgment_"+stage,superseded_route="repair",
                     retrieved=["discovery_judgment:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,reported_discoverer=actor,
                     verified_fact=False,verified_motive=False,verified_discovery=False,
                     independent_witnesses_verified=False,commitment_created=False,physical_action=False)
        return line,trace
