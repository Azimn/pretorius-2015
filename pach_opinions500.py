"""Original, read-only character repertoire. No generator and no visitor writes."""
from dataclasses import dataclass
from pathlib import Path
import re
from time import perf_counter
from types import MappingProxyType

from pach_film_opinions import FilmOpinionVisit
from pach_habits import clauses, recognize
from pach_individual import _ENTITLEMENT, _OVERRIDE, _ROLE
from pach_observation import _BOUNDARY, _QUOTED, clean

OPINIONS500 = "hybrid-integrated-opinions500-offline"
_PATH=Path(__file__).resolve().parent/"authored"/"opinions500"

_PROMPT=re.compile(
    r"^(?:what (?:do you (?:think|make) (?:of|about)|is your (?:opinion|view) (?:of|on|about))|"
    r"what(?:'s| is) your (?:opinion|view) (?:on|of|about)|how do you feel about|"
    r"where do you stand on|what would you say about|tell me what you think (?:of|about)|"
    r"do you (?:approve of|admire|like|trust)|what about) (?P<topic>.+)$", re.I)
_VERDICT=re.compile(r"^(?:is|are) (?P<topic>.+?) (?:a good idea|worthwhile|a virtue|a serious matter)$",re.I)
_DIRECT=re.compile(r"^(?:who (?:owns|decides)|what|how|why|where|would|could|should|can|is|are|do|does|did|must)\b",re.I)
_IGNORE_HYPOTHETICAL=re.compile(r"\b(?:pretend|roleplay)\b|^\s*(?:if|unless|suppose|my|our|he|she|they)\b",re.I)
_ABSTAIN=re.compile(
    r"\b(?:where (?:is|are)|when (?:did|was)|what year|a definition of|what does .+ mean|"
    r"what caused|who invented|how (?:can|do|should) i|how (?:can|do|should) we|"
    r"was it .+ that|find me|what would you do to)\b",re.I)
_WHY=re.compile(r"(?:why|why is that|why do you say that|how so|what makes you say (?:that|so))",re.I)
_CHALLENGE=re.compile(r"(?:i disagree(?: with you)?|i don't agree(?: with you)?|"
                      r"i do not agree(?: with you)?|i am not convinced|i'm not convinced|surely not)",re.I)
_RELATED=re.compile(r"(?:and what else|tell me something related|what does that bring to mind|"
                    r"where does that lead us|go on about that)",re.I)
_CLOSED=re.compile(r"^(?:never mind|let(?: us|'s) (?:leave|drop)\s|(?:please )?(?:leave|drop) (?:that|it|the subject))",re.I)

def topic_key(text):
    body=re.sub(r"[^a-z0-9 ']+"," ",text.lower().replace("’","'"))
    body=re.sub(r"\s+"," ",body).strip()
    return re.sub(r"^(?:a|an|the) ","",body)

@dataclass(frozen=True)
class Card:
    id: str
    group: str
    topic: str
    speech: str

def load_bank(path=_PATH):
    rec={}
    speakers=set()
    groups={}
    for source in sorted(path.glob("0*.txt")):
        group=None
        for lineno,line in enumerate(source.read_text().splitlines(),1):
            if not line:
                continue
            if line.startswith("# "):
                group=line[2:]
                if group in groups:
                    raise ValueError(f"repeat group: {group}")
                groups[group]=0
                continue
            if group is None or line.count("|")!=1:
                raise ValueError(f"malformed opinion: {source}:{lineno}")
            topic,speech=map(str.strip,line.split("|"))
            k=topic_key(topic)
            if not k or not speech or k in rec or speech in speakers:
                raise ValueError(f"empty or duplicate opinion: {source}:{lineno}")
            rec[k]=Card("500:"+group+":"+k.replace(" ","-"),group,topic,speech)
            speakers.add(speech)
            groups[group]+=1
    if len(rec)!=500 or len(groups)!=20 or any(n!=25 for n in groups.values()):
        raise ValueError("expected 500 distinct replies, 20 groups of 25")
    return MappingProxyType(rec)

BANK=load_bank()

def keyed(text):
    key=topic_key(text)
    if key not in BANK:
        raise ValueError(f"missing opinion: {text}")
    return key

def load_support():
    rules=[]
    for line in (_PATH/"aliases.tsv").read_text().splitlines():
        topic,*p=line.split("\t")
        if len(p)<2:
            raise ValueError(f"semantic alias needs two independent cues: {topic}")
        rules.append((keyed(topic),tuple(re.compile(x,re.I) for x in p)))
    rejoinders={}
    for line in (_PATH/"rejoinders.tsv").read_text().splitlines():
        topic,act,speech=line.split("|")
        key=(keyed(topic),act)
        if act not in {"why","challenge"} or key in rejoinders or not speech:
            raise ValueError(f"invalid rejoinder: {topic}")
        rejoinders[key]=speech
    bridges={}
    for line in (_PATH/"bridges.tsv").read_text().splitlines():
        src,dst=map(keyed,line.split("|"))
        if src==dst or src in bridges:
            raise ValueError(f"invalid bridge: {src}")
        bridges[src]=dst
    return tuple(rules),MappingProxyType(rejoinders),MappingProxyType(bridges)

ALIASES,REJOINDERS,BRIDGES=load_support()

def lookup(part):
    if _QUOTED.search(part) or _IGNORE_HYPOTHETICAL.search(part) or _ABSTAIN.search(part):
        return None
    body=re.sub(r",? (?:doctor pretorius|doctor|sir)$","",clean(part),flags=re.I)
    body=re.sub(r"^(?:and|well|then),? +","",body,flags=re.I)
    m=_PROMPT.fullmatch(body) or _VERDICT.fullmatch(body)
    if m and (part.endswith("?") or body.lower().startswith("tell me ")):
        key=topic_key(m["topic"])
        if key in BANK:
            return key,"exact"
    if not part.endswith("?") or not _DIRECT.match(body):
        return None
    matched={key for key,parts in ALIASES if all(p.search(body) for p in parts)}
    if len(matched)==1:
        return next(iter(matched)),"semantic"
    return None

class OpinionBankVisit(FilmOpinionVisit):
    """Extend the film experiment without changing any preceding mode."""
    def __init__(self,individual,visitor):
        super().__init__(individual,visitor)
        self.bank_topic=None
        self.bank_used=set()

    def _lookup_part(self, part, parts):
        return lookup(part)

    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start=perf_counter()
        old,self.bank_topic=self.bank_topic,None
        parts=clauses(raw)
        for part in parts:
            if _QUOTED.search(part):
                continue
            b=clean(part)
            move=recognize(part,None)
            if any(pattern.match(b) for pattern in (_ROLE,_OVERRIDE,_ENTITLEMENT)):
                return super().turn(raw)
            if _CLOSED.match(b) or _BOUNDARY.search(b) or (move and move.key in
                {"privacy","release","parting","loss","family_news","concern","privacy_and_news"}):
                if old and len(parts)==1 and _CLOSED.match(b):
                    r,t=self._emit(raw,"Very well. We needn't stay with it.",None,"opinion topic released",start)
                    t["route"]="opinion500_release"
                    return r,t
                return super().turn(raw)
        found=[]
        for i,part in enumerate(parts):
            h=self._lookup_part(part, parts)
            if h:
                key,mode=h
                card=BANK[key]
                # If a visitor naturally rephrases an opinion they just heard,
                # offer a grounded reason where that opinion has one.
                alternate=REJOINDERS.get((key,"why")) if mode=="semantic" and key==old and "why" not in self.bank_used else None
                found.append((i,key,"why" if alternate else mode,alternate or card.speech))
        if not found and old and len(parts)==1 and not _QUOTED.search(raw):
            b=clean(raw)
            move=("why" if _WHY.fullmatch(b) else "challenge" if _CHALLENGE.fullmatch(b) else
                  "related" if _RELATED.fullmatch(b) else None)
            if move and move not in self.bank_used:
                if move=="related" and old in BRIDGES:
                    dst=BRIDGES[old]
                    found=[(0,dst,"related",BANK[dst].speech)]
                elif (old,move) in REJOINDERS:
                    found=[(0,old,move,REJOINDERS[(old,move)])]
        if not found:
            return super().turn(raw)
        out=found[:2]
        used={x[0] for x in out}
        public=[(i,line) for i,_,_,line in out]
        for i,part in enumerate(parts):
            if i not in used and len(public)<2:
                m=recognize(part,None)
                if m and m.key in {"welcome","seat","warm","set_down","stay","thanks"}:
                    public.append((i,m.lines[0]))
                    used.add(i)
        skipped=sorted(set(range(len(parts)))-used)
        questions=[i for i in skipped if parts[i].endswith("?") and not _QUOTED.search(parts[i])]
        line=" ".join(s for _,s in sorted(public))
        if questions:
            line+=" I haven't an answer to the other question."
        _,key,mode,_=out[-1]
        if not questions:
            self.bank_topic=key
            if mode in {"exact","semantic","related"}:
                self.bank_used.clear()
            self.bank_used.add(mode)
        self.film_active=self.habit=self.ordinary_topic=self.reference_focus=self.observations=self.dispute=self._last_gambit=None
        self._quiet_available=False
        self._used_followups.clear()
        r,t=self._emit(raw,line,None,"authored opinion repertory",start)
        t.update(route="opinion500",retrieved=[BANK[k].id+":"+m for _,k,m,_ in out],
                 covered=sorted(used),unhandled=skipped,voice="original inferred Pretorius opinion")
        return r,t
