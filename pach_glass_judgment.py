"""Opt-in scientific conversation: reported glass observation versus explanation."""
import re
from pach_garden_judgment import GardenJudgmentVisit
from pach_observation import _QUOTED

GLASS_JUDGMENT = "hybrid-integrated-glass-judgment-offline"
_REPORT = r"(?:My|A) colleague (?:tells me(?: that)?|reports(?: that)?) a spot appeared on a glass plate (?:only )?after (he|she) breathed (?:upon|on) it\. (He|She) insists (?:that|it) proves (his|her) theory[.!]?"
_DETAIL = r"The plate was clear beforehand\. The spot appeared within a few seconds[.!]?"
_CONTROL = r"(He|She) has not tried a second plate\. (He|She) takes the first result as sufficient[.!]?"
_OBSERVE = r"The observation seems real enough\. I (?:don't|do not) know what it proves[.!]?"
_CHALLENGE = r"(He|She) says repeating it would be a waste of time\. I am not convinced[.!]?"
_CLOSE = r"I(?:'ll| shall) suggest that (he|she) separate the result from (his|her) explanation[.!]?"
_UNCERTAIN = r"I(?:'m| am) not sure I can tell you more about that[.!]?"

def glass_opening(raw):
    if _QUOTED.search(raw):
        return None
    m = re.fullmatch(_REPORT,raw,re.I)
    if m:
        actor,subject,possessive=(x.lower() for x in m.groups())
        if actor == subject and possessive == {"he":"his","she":"her"}[actor]:
            return actor
    return None

def glass_move(raw,stage,actor):
    if _QUOTED.search(raw):
        return None
    m = re.fullmatch(_CLOSE,raw,re.I)
    if m and tuple(x.lower() for x in m.groups()) == (actor,{"he":"his","she":"her"}[actor]):
        return "close"
    if stage != "uncertain" and re.fullmatch(_UNCERTAIN,raw,re.I):
        return "uncertain"
    if stage == "opening":
        if re.fullmatch(_DETAIL,raw,re.I):
            return "detail"
    if stage in ("opening","detail") and re.fullmatch(_OBSERVE,raw,re.I):
        return "observation"
    if stage in ("opening","detail","observation"):
        m = re.fullmatch(_CONTROL,raw,re.I)
        if m and all(x.lower()==actor for x in m.groups()):
            return "control"
    if stage in ("opening","detail","observation","control"):
        m = re.fullmatch(_CHALLENGE,raw,re.I)
        if m and m[1].lower()==actor:
            return "challenge"
    return None

LINES = {
    "opening":"A spot on glass is hardly a certificate of truth. Moisture from the breath may condense there. What was the plate like beforehand?",
    "detail":"Then you have an account of when the spot appeared. You have not yet disposed of the temperature or the condition of the surface. Was another plate tried?",
    "observation":"Quite a proper distinction. The spot may be genuine and the explanation quite fanciful. I should want a comparison before awarding anyone a discovery.",
    "control":"One plate! How economical. Compare the plates at the same temperature, one breathed upon and one left alone. That would be more instructive than another recital of the theory.",
    "challenge":"A waste of time? I should think a repetition rather less expensive than defending a conclusion for which one has insufficient evidence.",
    "uncertain":"Very well. There is nothing disgraceful in leaving the explanation unsettled until there is more to examine.",
    "close":"Precisely. Let the spot retain its modest dimensions; it need not carry an entire theory upon its shoulders.",
}

class GlassJudgmentVisit(GardenJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._glass_exchange=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._glass_exchange=self._glass_exchange,None
        raw=text.strip().replace("’","'")
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(text.strip(),reply)):
            return reply,trace
        actor=glass_opening(raw)
        if actor:
            stage,origin="opening",text.strip()
        elif pending and pending[0]==prior:
            _,actor,last,origin=pending
            stage=glass_move(raw,last,actor)
            if stage is None:return reply,trace
        else:return reply,trace
        line=LINES[stage]
        self.history[-1]=(text.strip(),line)
        if stage!="close":
            self._glass_exchange=(self._question_binding(),actor,stage,origin)
        trace.update(route="glass_judgment_"+stage,superseded_route="repair",
                     retrieved=["glass_judgment:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,reported_colleague=actor,
                     verified_fact=False,observed_plate=False,verified_cause=False,
                     experiment_performed=False,commitment_created=False,physical_action=False)
        return line,trace
