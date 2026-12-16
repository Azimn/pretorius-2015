"""Native public thread continuity informed by the executed Emora graph.

Only exact, actually spoken authored content licenses a continuation. The
canonical native response and all authority/privacy routes retain precedence.
No upstream dependency or private material is imported.
"""
from dataclasses import dataclass, replace
import re
from pach_commons import turn_signal
from pach_grounding import safe, INDEX, subject_key
from pach_habits import clauses
from pach_narration import normalize
from pach_opinions500 import BANK, REJOINDERS, BRIDGES
from pach_private_life import BANK as LIFE, match as life_match, RELEASE, PRESS
from pach_film_opinions import normalize as life_normalize

PUBLIC={k:c for k,c in LIFE.items() if c.gate==0 and not c.private}
WHY=re.compile(r"why|why is that|why do you say that|how so|what makes you say that|what is your reasoning|what leads you to that conclusion|go on|tell me more")
CHALLENGE=re.compile(r"i disagree(?: with you)?|i do not agree(?: with that)?|i am not convinced|surely not|i cannot agree with that|that does not convince me")
RELATED=re.compile(r"and what else|tell me something related|what does that bring to mind|where does that lead us|go on about that")
DETAIL=re.compile(r"go on|tell me more|what happened next|and then|can you give an example|do go on|what was it like")
RESUME=re.compile(r"(?:now,? )?where were we|what were you saying|shall we return to that|please continue")
DROP=re.compile(r"never mind|let us (?:leave that|drop the subject)|enough about that|we need not talk about that")
ENVELOPE=re.compile(r"(?:what is your position on|what is your opinion on|what do you think about|how do you regard) (?P<subject>[^?!;,:.]{1,120})")
OPEN_STORY={
    "have you ever tried painting":"painting",
    "have you tried painting yourself":"painting",
    "tell me about your painting":"painting",
    "what concert do you remember":"concert",
    "tell me about a concert":"concert",
    "do you keep letters":"letters",
    "what sort of letters do you keep":"letters",
    "tell me about your correspondence":"letters",
    "have you ever made a mistaken chart":"wrong_chart",
    "what happened to the chart":"wrong_chart",
    "tell me about your wrong chart":"wrong_chart",
}

@dataclass(frozen=True)
class Thread:
    kind: str
    key: str
    used: frozenset
    spoken: str
    paused: bool=False

@dataclass(frozen=True)
class Proposal:
    thread: Thread | None
    speech: str
    act: str
    key: str

def body(raw):
    return normalize(raw).rstrip("?").strip()

def eligible(raw):
    if not safe(raw) or len(clauses(raw))!=1:
        return False
    life=life_match(life_normalize(raw))
    return not (life and life.id not in PUBLIC) and not PRESS.match(body(raw))

def released(raw):
    return bool(turn_signal(raw) in {"release","depart"} or DROP.fullmatch(body(raw)) or RELEASE.fullmatch(life_normalize(raw)))

def observe(raw, speech, trace, old, blocked=frozenset()):
    """Observe the selected native output, never hypothetical shadow output."""
    if not eligible(raw) or released(raw):
        return None
    route=trace.get("route")
    retrieved=trace.get("retrieved",[])
    if trace.get("unhandled") or trace.get("reaction_partial"):
        return None
    if route=="habit" and retrieved==["habit:visitor_request_drink"] and old:
        return replace(old,spoken=speech,paused=True)
    # Explicit public opinion content must be both licensed by route and exact.
    if route in {"opinion500","grounded_public","public_thread"}:
        for key,card in BANK.items():
            if route=="opinion500" and not any(x.startswith(card.id+":") for x in retrieved):
                continue
            if route=="grounded_public" and not any(x.endswith(":"+key) and x.startswith("grounding:") for x in retrieved):
                continue
            if route=="public_thread" and trace.get("thread_key")!=key:
                continue
            act="opening" if speech==card.speech else next((a for a in ("why","challenge") if REJOINDERS.get((key,a))==speech),None)
            if act:
                used=old.used if old and old.kind=="opinion" and old.key==key else frozenset()
                return Thread("opinion",key,used|{act},speech)
    if route in {"private_life","conversation_recollection","public_thread"}:
        for key,card in PUBLIC.items():
            if key in blocked:
                continue
            if route=="public_thread" and trace.get("thread_key")!=key:
                continue
            if route!="public_thread" and not any(x in {"private:"+key+":opening","private:"+key+":detail","private:"+key+":retelling"} for x in retrieved):
                continue
            if speech in card.opening or speech in card.detail:
                used=old.used if old and old.kind=="story" and old.key==key else frozenset()
                return Thread("story",key,used|{speech},speech)
    return None

def propose(raw,previous,old,recent,blocked=frozenset()):
    if not eligible(raw) or released(raw):
        return None
    b=body(raw)
    # Exact subject entry, not loose keyword selection. The native matcher has
    # already had its chance; these envelopes and public aliases fill gaps.
    m=ENVELOPE.fullmatch(b)
    if m and raw.rstrip().endswith("?"):
        key=INDEX.get(subject_key(m["subject"]))
        if key and BANK[key].speech not in recent:
            line=BANK[key].speech
            return Proposal(Thread("opinion",key,frozenset({"opening"}),line),line,"opening",key)
    key=OPEN_STORY.get(b)
    if key in PUBLIC and key not in blocked:
        line=next((s for s in PUBLIC[key].opening if s not in recent),None)
        if line:
            return Proposal(Thread("story",key,frozenset({line}),line),line,"opening",key)
    if not old or old.spoken!=previous or old.key in blocked:
        return None
    resume=bool(RESUME.fullmatch(b))
    if old.paused and not resume:
        return None
    if resume and not old.paused:
        return None
    if old.kind=="opinion":
        key=old.key
        # All broad elaboration forms share the same reason-first ordering.
        elaborate = b in {"go on", "tell me more", "do go on"}
        act="why" if resume or elaborate or WHY.fullmatch(b) else "challenge" if CHALLENGE.fullmatch(b) else None
        if act and act not in old.used and (key,act) in REJOINDERS:
            line=REJOINDERS[key,act]
            if line not in recent:
                return Proposal(Thread("opinion",key,old.used|{act},line),line,act,key)
        # Broad elaboration may use an authored topic bridge after a reason
        # is unavailable or spent. A specific causal question must not.
        if (RELATED.fullmatch(b) or elaborate) and key in BRIDGES:
            target=BRIDGES[key]
            line=BANK[target].speech
            if line not in recent:
                return Proposal(Thread("opinion",target,frozenset({"opening"}),line),line,"related",target)
        if resume:
            line="We were speaking of "+BANK[key].topic+"."
            if line not in recent:
                return Proposal(replace(old,spoken=line,paused=False),line,"resume",key)
    if old.kind=="story" and (resume or DETAIL.fullmatch(b)):
        key=old.key
        card=PUBLIC[key]
        line=next((s for s in card.detail if s not in old.used and s not in recent),None)
        if line:
            return Proposal(Thread("story",key,old.used|{line},line),line,"detail",key)
    return None
