"""Opt-in garden conversation: reported display, seasonality and value judgments."""
import re
from pach_literary_judgment import LiteraryJudgmentVisit
from pach_observation import _QUOTED

GARDEN_JUDGMENT = "hybrid-integrated-garden-judgment-offline"
_OPEN = r"My neighbou?r has filled (his|her) garden with (?:plants|flowers) that all (?:flower|bloom) at once\. (?:Very impressive|Splendid) for a (?:week|fortnight), rather (?:desolate|bare) afterwards?[.!]?"
_DETAIL = r"Mostly tulips\. (He|She) has a magnificent row of them beside the wall[.!]?"
_PRIDE = r"(He|She) is (?:exceptionally|rather|very) proud of the display[.!]?"
_REFUSE = r"(He|She) refuses to plant anything that flowers later because (he|she) thinks the arrangement would be spoiled[.!]?"
_PREF = r"I should prefer a garden that has something to offer throughout the year[.!]?"
_CLOSE = r"I shall leave (him|her) to (his|her) tulips[.!]?"
_UNCERTAIN = r"I(?:'m| am) not sure I can tell you more about that[.!]?"

def garden_opening(raw):
    if _QUOTED.search(raw):
        return None
    m = re.fullmatch(_OPEN, raw, re.I)
    return {"his":"he", "her":"she"}[m[1].lower()] if m else None

def garden_move(raw, stage, actor):
    if _QUOTED.search(raw):
        return None
    m = re.fullmatch(_CLOSE, raw, re.I)
    if m and tuple(x.lower() for x in m.groups()) == {"he":("him","his"), "she":("her","her")}.get(actor):
        return "close"
    if stage in ("opening","detail","pride","restriction","preference") and re.fullmatch(_UNCERTAIN, raw, re.I):
        return "uncertain"
    if stage == "opening":
        m = re.fullmatch(_DETAIL, raw, re.I)
        if m and m[1].lower() == actor:
            return "detail"
    if stage in ("opening","detail"):
        m = re.fullmatch(_PRIDE, raw, re.I)
        if m and m[1].lower() == actor:
            return "pride"
    if stage in ("opening","detail","pride"):
        m = re.fullmatch(_REFUSE, raw, re.I)
        if m and all(x.lower() == actor for x in m.groups()):
            return "restriction"
    if stage in ("opening","detail","pride","restriction") and re.fullmatch(_PREF, raw, re.I):
        return "preference"
    return None

LINES = {
    "opening":"A magnificent performance, apparently, followed by an empty stage. Does the garden have anything to offer later in the season?",
    "detail":"A row of tulips may be splendid. I should give something else its turn when the tulips are over. Is the omission deliberate?",
    "pride":"Pride is quite understandable. It does not lengthen the flowering season. I should prefer a garden with a second act.",
    "restriction":"Then your neighbour seems to value the arrangement more than its duration. A later display need not necessarily spoil the first.",
    "preference":"So should I. A succession of pleasures seems preferable to a single brief triumph; flowers need not all be on parade at once.",
    "uncertain":"Never mind. The merits of the display are a separate question from how long it pleases its owner.",
    "close":"By all means. The tulips are not ours to rearrange.",
}

class GardenJudgmentVisit(LiteraryJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._garden_exchange = None

    def turn(self,text):
        prior = self._question_binding()
        pending,self._garden_exchange = self._garden_exchange,None
        raw = text.strip().replace("’","'")
        reply,trace = super().turn(text)
        if not (trace.get("route") == "repair" and trace.get("calls") == 0 and self.history[-1] == (text.strip(),reply)):
            return reply,trace
        actor = garden_opening(raw)
        if actor:
            stage,origin = "opening",text.strip()
        elif pending and pending[0] == prior:
            _,actor,last,origin = pending
            stage = garden_move(raw,last,actor)
            if not stage:
                return reply,trace
        else:
            return reply,trace
        line = LINES[stage]
        self.history[-1] = (text.strip(),line)
        if stage != "close":
            self._garden_exchange = (self._question_binding(),actor,stage,origin)
        trace.update(route="garden_judgment_"+stage,superseded_route="repair",
                     retrieved=["garden_judgment:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,
                     reported_owner=actor,verified_fact=False,observed_garden=False,
                     diagnosed_soil=False,commitment_created=False,physical_action=False)
        return line,trace
