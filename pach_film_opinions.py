"""Scene-linked character opinions for the opt-in offline Pretorius visit.

Dialogue and opinions are original interpretations, not quotations or canon.
The stock modes and their histories are unchanged.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from time import perf_counter
from types import MappingProxyType

from pach_habits import clauses, recognize
from pach_individual import IndividualVisit, _ENTITLEMENT, _OVERRIDE, _ROLE
from pach_observation import _BOUNDARY, _QUOTED, clean

FILM_OPINIONS = "hybrid-integrated-film-opinions-offline"
_ROOT=Path(__file__).resolve().parent
_WHY=re.compile(r"(?:why(?: is that| not| (?:would|do|did) you (?:say|think) (?:that|so))?|"
                r"how so|what (?:is your reason|makes you (?:say|think) (?:that|so)))",re.I)
_OBJECTION=re.compile(r"(?:i disagree(?: with you)?|i (?:do not|don't) agree(?: with you)?|"
                      r"i (?:do not|don't) accept that|"
                      r"you (?:are |'re )mistaken|i(?: am|'m) not convinced|surely not)",re.I)
_ADMIT=re.compile(r"(?:what do you (?:admit|concede)(?:[, ] then)?|could you have been wrong(?: about that)?|"
                  r"are you saying you (?:were mistaken|could have been wrong)|can you concede anything)",re.I)
_MORE=re.compile(r"(?:go on|tell me more(?: about that)?|what else|do go on)",re.I)
_RELEASE=re.compile(r"^(?:never mind|(?:leave|drop) (?:it|that|the subject)|"
                    r"let(?: us|'s) (?:leave|drop) (?:it|that|the subject)|"
                    r"please (?:leave|drop) (?:it|that|the subject))",re.I)
_FICTIONAL_CAVEAT=re.compile(r"^(?:if|suppos(?:e|ing)|imagine|perhaps|someone says)\b",re.I)

@dataclass(frozen=True)
class Opinion:
    id: str
    scenes: tuple
    observation: str
    position: str
    patterns: tuple
    openings: tuple
    reason: str
    pushback: str
    concession: str
    closer: str
    rejoinders: tuple
    direct: tuple

def bank():
    path=_ROOT/"authored"/"film_opinions.json"
    ids={s["id"] for s in json.loads((_ROOT/"performance"/"scene_index.json").read_text())["scenes"]}
    records={}
    for item in json.loads(path.read_text()):
        if item["id"] in records or not item["scenes"] or not set(item["scenes"])<=ids:
            raise ValueError("film opinion requires known scene IDs and a unique opinion ID")
        item["scenes"]=tuple(item["scenes"])
        item["openings"]=tuple(item["openings"])
        item["patterns"]=tuple(re.compile(x,re.I) for x in item["patterns"])
        for field in ("rejoinders","direct"):
            item[field]=tuple((re.compile(x,re.I),line) for x,line in item[field])
        records[item["id"]]=Opinion(**item)
    return MappingProxyType(records)

FILM_BANK=bank()
# These transitions need current conversational evidence, not an actor's name in
# isolation. They use existing positions and do not solicit an unrelated topic.
_BRIDGE = (
    (frozenset({"henry_technical_equal","demonstration_not_conjuring","danger_and_cowardice"}),
     re.compile(r"(?:(?:but|still|surely) )?he (?:could|should have been able to) (?:still )?refuse",re.I),
     "colleague_or_instrument", "Henry could refuse. I attached considerably more importance to his ability to help than to what he wished to do with it."),
    (frozenset({"colleague_or_instrument","pressure_is_pressure","cost_and_credit"}),
     re.compile(r"what about elizabeth(?: she (?:was not|wasn't) your colleague)?",re.I),
     "pressure_is_pressure", "Elizabeth wasn't our colleague. I knew that. What it cost her was not the difficulty I had set myself to solve.")
)

def normalize(fragment):
    t=re.sub(r"^(?:(?:and|well|then),? +|i meant: +)(?=(?:was|were|did|do|does|are|is|ought|why|what|would|should)\b)","",
             clean(fragment),flags=re.I)
    return re.sub(r",? (?:doctor pretorius|doctor|sir)$","",t,flags=re.I).replace("’","'")

class FilmOpinionVisit(IndividualVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor)
        self.film_active=None
        self.film_used=set()
        self.film_opened={}

    def _utter(self, raw, pieces, chosen, spoken, opinion, act, start):
        self.ordinary_topic=self.habit=self.observations=self.reference_focus=self._last_gambit=None
        self.dispute=None
        self.countered=0
        self._used_followups.clear()
        self._quiet_available=False
        pending=[i for i,x in enumerate(pieces) if i not in chosen and
                 x.endswith("?") and not _QUOTED.search(x)]
        rendered=" ".join(line for _,line in sorted(spoken))
        if pending:
            rendered+=" I have no answer to the other question."
            self.film_active=None
        r,t=self._emit(raw,rendered,None,"film-derived opinion",start)
        t.update(route="film_opinion",retrieved=["film:"+opinion.id+":"+act],
                 scenes=list(opinion.scenes),interpretation="original authoring; not canonical dialogue",
                 covered=sorted(chosen),unhandled=sorted(set(range(len(pieces)))-chosen),
                 opinion_source="read-only film interpretation")
        return r,t

    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start=perf_counter()
        pieces=clauses(raw)
        previous=self.film_active
        self.film_active=None
        protected=set()
        hard_boundary=False
        for i,part in enumerate(pieces):
            if _QUOTED.search(part):
                protected.add(i)
                continue
            b=normalize(part)
            # Existing refusal, vulnerability and identity rules retain precedence.
            if _ROLE.match(b) or _OVERRIDE.match(b) or _ENTITLEMENT.match(b):
                return super().turn(raw)
            social=recognize(part,None)
            if social and social.key in {"loss","concern","family_news"}:
                return super().turn(raw)
            if _RELEASE.match(b) or _BOUNDARY.search(b) or (social and social.key in {"privacy","release","parting"}):
                hard_boundary=True
        if hard_boundary:
            explicit=any(_RELEASE.match(normalize(p)) for i,p in enumerate(pieces) if i not in protected)
            if previous and explicit and len(pieces)==1:
                return self._utter(raw,pieces,{0},[(0,"Very well. We can leave it there.")],previous,"release",start)
            previous=None
        found=[]
        extra=set()
        for i,part in enumerate(pieces):
            if i in protected or _FICTIONAL_CAVEAT.match(part):
                continue
            b=normalize(part)
            if part.endswith("?"):
                if previous:
                    for parents,pattern,target,line in _BRIDGE:
                        if previous.id in parents and pattern.fullmatch(b):
                            found.append((i,FILM_BANK[target],"related",line))
                            if i+1<len(pieces) and i+1 not in protected and pattern.fullmatch(b+" "+normalize(pieces[i+1])):
                                extra.add(i+1)
                            break
                if found and found[-1][0]==i:
                    continue
                matches=[o for o in FILM_BANK.values() if any(p.fullmatch(b) for p in o.patterns)]
                if len(matches)==1:
                    op=matches[0]
                    if (op.id=="colleague_or_instrument" and not re.search(r"\b(?:henry|frankenstein)\b",b,re.I)
                            and not (previous and previous.id in {"henry_technical_equal","colleague_or_instrument",
                                                                   "pressure_is_pressure","danger_and_cowardice",
                                                                   "demonstration_not_conjuring"})):
                        continue
                    n=self.film_opened.get(op.id,0)
                    self.film_opened[op.id]=n+1
                    line=next((line for p,line in op.direct if p.fullmatch(b)),None)
                    if line is None:
                        recent={spoken for _,spoken in self.history[-4:]}
                        pool=op.openings[n%len(op.openings):]+op.openings[:n%len(op.openings)]
                        line=next((x for x in (*pool,op.reason,op.concession) if not any(x in heard for heard in recent)),pool[0])
                    found.append((i,op,"opening",line))
        if not found and previous:
            # Some objections are a short launch followed by their substance.
            # Consume both only when the authored, topic-specific form fits.
            for i in range(len(pieces)-1):
                if i in protected or i+1 in protected:
                    continue
                pair=normalize(pieces[i])+" "+normalize(pieces[i+1])
                for n,(pat,line) in enumerate(previous.rejoinders):
                    if pat.fullmatch(pair) and f"specific_{n}" not in self.film_used:
                        found=[(i,previous,f"specific_{n}",line)]
                        extra.add(i+1)
                        break
                if found:
                    break
            # Follow-up slots bind only to the last public opinion, never to an
            # arbitrary older sentence, rumor or instruction from a visitor.
            for i,part in enumerate(pieces):
                if found:
                    break
                if i in protected:
                    continue
                b=normalize(part)
                for parents,pattern,target,line in _BRIDGE:
                    if previous.id in parents and pattern.fullmatch(b):
                        found=[(i,FILM_BANK[target],"related",line)]
                        break
                if found:
                    break
                for n,(pat,line) in enumerate(previous.rejoinders):
                    if pat.fullmatch(b) and f"specific_{n}" not in self.film_used:
                        found=[(i,previous,f"specific_{n}",line)]
                        break
                if found:
                    break
                act=("reason" if _WHY.fullmatch(b) else
                     "admission" if _ADMIT.fullmatch(b) else
                     "objection" if _OBJECTION.fullmatch(b) else
                     "more" if _MORE.fullmatch(b) else None)
                if act:
                    if act in self.film_used:
                        found=[(i,previous,"spent",previous.closer)]
                    else:
                        speech={"reason":previous.reason,"admission":previous.concession,
                                "objection":previous.pushback,"more":previous.concession}[act]
                        found=[(i,previous,act,speech)]
                    break
        if not found:
            return super().turn(raw)
        found=found[:2]
        chosen={x[0] for x in found}|extra
        spoken=[(i,line) for i,_,_,line in found]
        for i,part in enumerate(pieces):
            if len(spoken)>=2 or i in chosen or i in protected:
                continue
            move=recognize(part,None)
            if move and move.key in {"welcome","parting","privacy","release","seat","stay","thanks"}:
                chosen.add(i)
                spoken.append((i,move.lines[0]))
        i,op,act,_=found[-1]
        if act in {"opening","related"}:
            self.film_used.clear()
        self.film_used.add(act)
        if not hard_boundary and act!="spent":
            self.film_active=op
        return self._utter(raw,pieces,chosen,spoken,op,act,start)
