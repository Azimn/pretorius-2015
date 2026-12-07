"""Research-derived public opinions and private conversational discretion.

The film is canon. Critical readings inform authored stances, not a factual
sexual identity, undocumented relationship, or autobiographical episode.
The host owns partner identity. Trust is behavioral, never demographic.
"""
from dataclasses import dataclass, field
import json
from pathlib import Path
import re

_PATH=Path(__file__).resolve().parent/"authored"/"critical_readings.json"
_DATA=json.loads(_PATH.read_text(encoding="utf-8"))
_CARDS=tuple((card,re.compile(card["pattern"],re.I)) for card in _DATA["cards"])
BY_ID={card["id"]:card for card,_ in _CARDS}
assert len(BY_ID)==len(_CARDS)
assert all(c["tier"] in (0,3,5) and c["sources"] and c["scenes"] and len(c["openings"])>=2 for c,_ in _CARDS)

# Explicit acts, not claimed virtue, flattery, private disclosure, identities,
# sentiment, length of messages, or mere session duration.
_CREDIT=tuple((key,re.compile(p,re.I)) for key,p in (
 ("discretion",r"(?:of course[,.]? )?(?:you need not|you needn't|you do not have to|you don't have to) (?:answer|tell me|explain|say anything)(?: (?:that|if you (?:do not|don't) wish))?"),
 ("choice",r"(?:you are|you're) (?:quite )?free to (?:decline|disagree|refuse|say no)"),
 ("evidence",r"(?:could|would|might) we (?:examine|compare|consider|look at) (?:the|our|my|these) (?:evidence|observations|results|readings|specimen|apparatus|figures)(?: together)?"),
 ("correction",r"(?:i was mistaken|i was wrong|i stand corrected|you were right about that)"),
 ("apology",r"(?:i beg your pardon|i am sorry|i'm sorry)[,.]? (?:i (?:should not|shouldn't|did not mean to|didn't mean to) (?:press you|pry|order you about|intrude))"),
 ("respectful_departure",r"(?:thank you|many thanks) for (?:your company|the conversation|your time)"),
))
_WHY=re.compile(r"(?:why|why is that|why do you say that|how so|what do you mean by that)",re.I)
_CLOSE=re.compile(r"(?:never mind|drop (?:it|the subject)|leave (?:it|that|the subject)|i would rather not discuss it)",re.I)
_QUOTE=re.compile(r'["“”]|(?<!\w)[\x27‘][^’\x27]+[\x27’](?!\w)')
_PRIVATE_DEFLECTIONS=(
 "My dear fellow, we are not sufficiently acquainted for that question.",
 "That is a rather personal inquiry. I think I shall keep my own counsel.",
 "You may be curious. I am not obliged to be forthcoming.",
)
_PRESSURE_DEFLECTIONS=(
 "I have already declined to discuss it.",
 "Persistence is not an argument for intimacy.",
 "That will do. Let us speak of something else.",
)

@dataclass
class Discretion:
    value: int=0
    earned: set[str]=field(default_factory=set)
    closed: set[str]=field(default_factory=set)
    active: str|None=None
    openings: dict[str,int]=field(default_factory=dict)
    reasons: set[str]=field(default_factory=set)

    def start(self):
        self.earned.clear()
        self.closed.clear()
        self.active=None
        self.openings.clear()
        self.reasons.clear()

    def observe(self,text):
        # Two distinct acts maximum per encounter. No repeated farming.
        body=text.strip().rstrip(".!?").replace("’","'")
        if _QUOTE.search(body) or len(self.earned)>=2:
            return False
        for key,pattern in _CREDIT:
            if key not in self.earned and pattern.fullmatch(body):
                self.earned.add(key)
                self.value=min(6,self.value+1)
                return True
        return False

    def violation(self,severity=2):
        self.value=max(0,self.value-severity)
        self.active=None

    def choose(self,text,recent):
        raw=text.strip()
        old,self.active=self.active,None
        if _QUOTE.search(raw):
            return None
        body=raw.rstrip(".!?").replace("’","'")
        if _CLOSE.fullmatch(body):
            return None
        if old and _WHY.fullmatch(body):
            card=BY_ID[old]
            if card["tier"]<=self.value and old not in self.reasons:
                self.reasons.add(old)
                self.active=old
                return card,card["reason"],"reason"
            return None
        matches=[c for c,p in _CARDS if p.fullmatch(body)]
        if len(matches)!=1:
            return None
        card=matches[0]
        key=card["id"]
        if card["tier"]>self.value:
            repeated=key in self.closed
            if repeated:
                self.violation(1)
            self.closed.add(key)
            pool=_PRESSURE_DEFLECTIONS if repeated else _PRIVATE_DEFLECTIONS
            line=next((x for x in pool if x not in recent),pool[-1])
            return card,line,"private_refusal"
        self.active=key
        n=self.openings.get(key,0)
        self.openings[key]=n+1
        lines=card["openings"]
        pool=lines[n%len(lines):]+lines[:n%len(lines)]
        line=next((x for x in pool if x not in recent),card["reason"])
        return card,line,"opinion"
