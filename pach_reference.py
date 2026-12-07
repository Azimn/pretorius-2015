"""Source-backed period knowledge plus a bounded, interruptible topic agenda.

The agenda is a conversation mechanism, not a historical memory or a timer.
Mauldin/Foner's Julia motivated grounded subject talk; TADS 3 ConvAgendaItem
motivated treating initiative as an opportunity gated by the host.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from time import perf_counter

from pach_habits import clauses, recognize
from pach_observation import ObservationVisit, _BOUNDARY, _QUOTED, clean

REFERENCE = "hybrid-integrated-reference-offline"
_DATA = Path(__file__).resolve().parent/"authored"/"period_knowledge.json"
_FACT_REQUEST = re.compile(r"(?:what|how|why|who|when|which|where|does|do|is|can|could|tell me|explain)\b",re.I)
_YIELD = re.compile(r"(?:what (?:shall|should) we (?:talk|speak) (?:of|about)|"
                    r"what (?:would you like to (?:talk about|discuss)|interests you(?: these days| just now)?)|"
                    r"you (?:choose|pick) (?:a|the) subject|choose a subject|"
                    r"have you anything (?:else )?to say|tell me (?:something that interests you|what interests you))",re.I)
_FOLLOW = re.compile(r"(?:why(?: is that| do you say that)?|how so|"
                     r"(?:do )?go on(?: then)?|tell me more|what do you mean|"
                     r"what makes you say that|what do you (?:mean|think) by that)",re.I)
_PREFERENCE_OVER_FACT = re.compile(
    r"(?:i(?:'d| would) rather (?:hear|know) )?(?:what (?:you (?:like|think)|do you (?:like|think)) about it"
    r"(?:,? not (?:how it works|what it does))?)",re.I)
_NO = re.compile(r"(?:no(?:,? thank you)?|not now|i (?:would|should) rather not|"
                 r"nothing of the kind|that will do)",re.I)
_STOP = re.compile(r"\b(?:leave me|goodbye|good night|don't ask|do not ask)\b",re.I)
_BROKEN = re.compile(r"\b(?:put the difficulty|what is it you want to find out|"
                     r"which part do you want my opinion on)\b",re.I)
_LIMIT = re.compile(r"^(?:when|in what year|where) (?:was|were|did)",re.I)
_HYPOTHETICAL = re.compile(r"\b(?:if|unless|supposing|imagine|hypothetically|might have|pretend)\b",re.I)

@dataclass(frozen=True)
class Knowledge:
    id: str
    topic: str
    anchor: re.Pattern
    patterns: tuple
    fact: str
    fact_alt: str
    detail: str
    develop: str
    opinion: str
    invite: str
    source: str
    source_note: str

def question_body(text):
    body=re.sub(r"^(?:and|well),? +(?=(?:how|why|what|when|where|who|does|is|would)\b)","",clean(text),flags=re.I)
    body=re.sub(r",? (?:doctor pretorius|doctor|sir)$","",body,flags=re.I)
    return re.sub(r",? (?:exactly|then)$","",body,flags=re.I)

def load_bank(path=_DATA):
    out={}
    for item in json.loads(path.read_text()):
        item["anchor"]=re.compile(item["anchor"],re.I)
        item["patterns"]=tuple((re.compile(p,re.I),field) for p,field in item["patterns"])
        if item["id"] in out or not item["source"].startswith("https://"):
            raise ValueError("duplicate knowledge ID or invalid source")
        if any(field not in {"fact","detail"} for _,field in item["patterns"]):
            raise ValueError("facts and opinions must have distinct lookup routes")
        out[item["id"]]=Knowledge(**item)
    return out

BANK=load_bank()
_DEFAULT=("lantern","stereoscope","pendulum","telegraph","cyanotype","brass")

class ReferenceVisit(ObservationVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual,visitor)
        self.reference_focus=None
        self.reference_act=None
        self.offered=set()
        self._quiet_available=False
        self._pause_used=False

    def _candidate(self, text, last):
        body=question_body(text)
        if not body or _QUOTED.search(text):
            return None
        if _HYPOTHETICAL.search(body):
            return None
        last_card=BANK.get(last)
        if last_card and _PREFERENCE_OVER_FACT.fullmatch(body):
            return last_card,"opinion"
        if last_card and _FOLLOW.fullmatch(body):
            field=("fact" if self.reference_act in ("invite","idle_offer") and body.lower().endswith("mean")
                   else "develop" if self.reference_act not in {"develop","detail"} else None)
            if self.reference_act in {"invite","idle_offer"} and body.lower() in {"go on","do go on","go on then","do go on then","tell me more"}:
                field="fact"
            if field:
                return last_card,field
        for card in BANK.values():
            if not card.anchor.search(body):
                # Only the same live topic can resolve an authored pronoun question.
                if card!=last_card or not re.search(r"\b(?:she|he|they|those)\b",body,re.I):
                    continue
            for pattern,field in card.patterns:
                if pattern.fullmatch(body):
                    return card,field
            opinion=re.match(r"^(?:do you (?:like|admire|care for|enjoy)|what do you (?:think|make) of|"
                             r"are you (?:fond of|partial to)) (?:a |the )?",body,re.I)
            if opinion and card.anchor.fullmatch(body[opinion.end():]):
                return card,"opinion"
        if _LIMIT.match(body):
            hits=[card for card in BANK.values() if card.anchor.search(body)]
            # Don't conflate date of invention, first demonstration, and publication.
            if len(hits)==1:
                return hits[0],"boundary"
        return None

    def _choose_topic(self):
        # Use only known recent subjects; editorial ordering reflects his tastes.
        # Never infer a visitor's consent or claim an anecdote actually happened.
        recent=" ".join(q for q,_ in self.history[-2:] if not _QUOTED.search(q))
        order=sorted(_DEFAULT,key=lambda k:not BANK[k].anchor.search(recent))
        for key in order:
            if key not in self.offered:
                return BANK[key]
        return None

    def on_conversation_pause(self):
        """Trusted host signal only. One unprompted proposal per open visit.

        Returns no speech unless the last turn left conversational space. Nothing
        is added to visitor history, and invoking this is not yet a UI behavior.
        """
        if (self._pause_used or not self._quiet_available or self.observations or
                self.reference_focus or not self.history):
            return None
        card=self._choose_topic()
        if not card:
            return None
        self._pause_used=True
        self._quiet_available=False
        self.offered.add(card.id)
        self.reference_focus=card.id
        self.reference_act="idle_offer"
        return card.invite, {"route":"reference_idle","calls":0,"recorded":None,
                             "retrieved":[card.id],"source":card.source,"stance":"authored_inference"}

    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start=perf_counter()
        pieces=clauses(raw)
        previous=self.reference_focus
        self.reference_focus=None
        self._quiet_available=False
        closed=False
        for piece in pieces:
            if not _QUOTED.search(piece):
                social=recognize(piece,None)
                if (_BOUNDARY.search(piece) or _STOP.search(piece)
                        or social and social.key in {"parting","privacy","release"}):
                    closed=True
        explicit_decline=previous and len(pieces)==1 and (
            _NO.fullmatch(question_body(raw)) or (closed and _BOUNDARY.search(raw)
                                                  and not raw.endswith("?")))
        if explicit_decline:
            self.observations=None
            self.habit=None
            self.ordinary_topic=None
            self._last_gambit=None
            self._used_followups.clear()
            r,t=self._emit(raw,"Very well. We needn't go into it.",None,"offered topic declined",start)
            t["route"]="reference_topic_declined"
            return r,t
        found=[]
        for i,text in enumerate(pieces):
            if closed and _FOLLOW.fullmatch(clean(text)):
                continue
            match=self._candidate(text, None if closed else previous)
            if match and (_FACT_REQUEST.match(clean(text)) or text.endswith("?") or
                          previous and (_FOLLOW.fullmatch(clean(text)) or _PREFERENCE_OVER_FACT.fullmatch(question_body(text)))):
                found.append((i,*match))
        requested=[i for i,text in enumerate(pieces)
                   if not _QUOTED.search(text) and _YIELD.fullmatch(question_body(text))]
        competing_question=any(s.endswith("?") and i not in requested for i,s in enumerate(pieces))
        if not found and requested and not closed and not competing_question:
            card=self._choose_topic()
            if card:
                found=[(requested[0],card,"invite")]
                self.offered.add(card.id)
            else:
                r,t=self._emit(raw,"I've had my turn. If there's a subject you prefer, by all means.",None,
                               "invitation budget exhausted",start)
                t["route"]="reference_no_new_topic"
                return r,t
        if not found:
            r,t=super().turn(raw)
            # A generic fallback or an unanswered question is not a true opening.
            self._quiet_available=(not closed and not self.observations and "?" not in raw
                                   and "?" not in r and not _BROKEN.search(r) and
                                   t["route"] in {"habit","authored","authored_social"} and
                                   not t.get("unhandled") and
                                   not any(x in {"habit:parting","habit:privacy","habit:release",
                                                 "habit:privacy_and_news"} for x in t.get("retrieved",[])))
            return r,t
        # Actual questions first; offer a subject only where explicitly invited.
        picked=found[:2]
        used={x[0] for x in picked}
        public=[]
        for i,card,field in picked:
            if field=="boundary":
                line="I don't know where it was done." if question_body(pieces[i]).lower().startswith("where") else "The date escapes me."
            else:
                line=getattr(card,field)
                if field=="fact" and any(line in said for _,said in self.history[-2:]):
                    line=card.fact_alt
            public.append((i,line))
        indices=sorted(set(range(len(pieces)))-used)
        for i in indices:
            move=recognize(pieces[i],None)
            if len(public)<2 and move and (move.key in {"seat","set_down","stay","warm","thanks","welcome",
                                                       "privacy","release","parting","air_open","air_shut"}):
                public.append((i,move.lines[0]))
                used.add(i)
        pending=[i for i,p in enumerate(pieces) if i not in used and p.endswith("?")]
        line=" ".join(t for _,t in sorted(public))
        if pending:
            line+=" I haven't an answer to the other question."
        card,field=picked[-1][1:]
        self.reference_focus=card.id if not (closed or pending or field=="boundary") else None
        self.reference_act=field
        self.observations=None
        self.habit=None
        self.ordinary_topic=None
        self._last_gambit=None
        self._used_followups.clear()
        reply,trace=self._emit(raw,line,None,"period knowledge or chosen topic",start)
        trace.update(route="reference",retrieved=[x[1].id+":"+x[2] for x in picked],
                     covered=sorted(used),unhandled=sorted(set(range(len(pieces)))-used),
                     sources=[x[1].source for x in picked],
                     authored_fields=[x[2] for x in picked])
        return reply,trace
