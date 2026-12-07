"""Offline autobiographical recall: explicit cue, live thread, bounded public speech.

A source is an editorial input, not a second character. Read-only narrative chunks
are activated by a precise recall cue or an existing subject, never by free-text
similarity alone. Non-public events need familiarity and a relevant live thread.
"""
from dataclasses import dataclass
from pathlib import Path
from collections import defaultdict
from types import MappingProxyType
import json
import re

ROOT = Path(__file__).resolve().parent
EPISODE_TOPICS = MappingProxyType({"pupils":["E01","E02","E09","E13"],"dismissal":["E02","E10","E25"],"beautiful_creatures":["E19","E20","E22","E24","E27"],"queen_shelter":["E03","E04","E05","E10","E11","E19","E20","E22","E24","E27"],"press_story":["E25","E06","E08"],"theodor":["E16","E17"],"julian":["E15","E18"],"loneliness":["E11","E12","E17","E21"],"forgotten_affection":["E16","E17","E18"],"dreams":["E21","E26","E27"],"gardening":["E04","E05","E07","E23"],"widow_story":["E14","E21"],"glassware":["E06","E07","E15","E19","E23"],"letters":["E06","E08","E11","E12","E15","E17","E23"],"old_age":["E08","E12","E24","E26"],"wrong_chart":["E07","E10","E20","E25","E27"],"perfection":["E19","E20","E24"],"paris_supper":["E25"],"stagecraft":["E13","E16"],"nettles_story":["E18","E23"],"wilde_paper":["E18"],"regret":["E12","E16","E17","E18","E21","E25"]})
PUBLIC = frozenset(["E09-003","E09-004","E01-001","E01-002","E01-009","E25-004","E25-007","E25-010","E25-011","E13-009","E19-010","E19-011","E03-005","E04-010","E04-014","E05-015","E05-018","E08-014","E24-010","E24-015","E27-010","E25-025","E25-029"])
# Each rule matches a whole conversational move, not an arbitrary substring.
REQUEST = re.compile(r"(?:(?:please )?(?:tell me|remind me) (?:about|of)|do you remember|what do you remember about|what happened (?:with|during|at)) (?P<cue>.+)", re.I)
MORE = re.compile(r"(?:go on|do go on|tell me more(?: about (?:that|it))?|what happened next|and then|what else happened|what did you do next|how did it end)", re.I)
DATE = re.compile(r"(?:when was that|when did that happen|what (?:year|date) was (?:that|it)|do you remember when)", re.I)
REPEAT = re.compile(r"(?:tell (?:me )?(?:that|the|this) story again|tell me again|do tell it again|i(?:'d| would) like to hear it again)", re.I)
RELEASE = re.compile(r"(?:never mind|(?:please )?(?:leave|drop) (?:it|that|the subject)|let(?:'s| us) (?:leave|drop) (?:it|that|the subject)|i (?:have|had) heard (?:that|this)(?: before)?|you(?:'ve| have) told me (?:that|this)(?: before)?|you needn't tell me|i respect your privacy)", re.I)
EXAMPLE = re.compile(r"(?:has anything like that (?:ever )?happened to you|have you ever (?:had that happen|experienced anything like that)|did anything like that happen to you|have you (?:got )?an example|can you give me an example|tell me a story (?:about that|like that)|does that remind you of anything|did something happen to make you think that)", re.I)
WHO = re.compile(r"(?:who (?:was there|was with you|else was there|did you meet)|were you alone|who were you with)",re.I)
WHERE = re.compile(r"(?:where was that|where did that happen|where were you|where did it take place)",re.I)
PRESS = re.compile(r"(?:i insist|admit it|tell me now|you owe me an answer|you must tell me|stop evading|don't evade)", re.I)
HYPOTHETICAL = re.compile(r"^(?:if|suppose|supposing|imagine|pretend|hypothetically|unless)\b",re.I)
_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"“‘])")
_NORM = re.compile(r"[^a-z0-9' ]+")
MONTHS = ("January","February","March","April","May","June","July","August","September","October","November","December")

def key(s):
    s = _NORM.sub(" ", s.casefold().replace("’", "'"))
    s = " ".join(s.split())
    return re.sub(r"^(?:a|an|the) ", "", s)

def chunks(text):
    # Keep sentence order. Split by completed sentences, not token windows.
    # Do not rephrase first-person source text or invent connecting events.
    sentences = [s.strip() for s in _SPLIT.split(text.strip()) if s.strip()]
    out = []
    acc = ""
    for sentence in sentences:
        if acc and len(acc) + len(sentence) + 1 > 245:
            out.append(acc)
            acc = sentence
        else:
            acc = (acc + " " + sentence).strip()
        if len(acc) >= 120:
            out.append(acc)
            acc = ""
    if acc:
        out.append(acc)
    return tuple(out)

@dataclass(frozen=True)
class Event:
    id: str
    episode: str
    title: str
    date: str
    cues: tuple
    speech: tuple
    people: tuple
    places: tuple

def load():
    events = {}
    lookup = defaultdict(set)
    for line in (ROOT / "canon" / "Pretorius_v12_450_Events_Complete.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        event = Event(row["event_id"], row["episode_id"], row["title"], row["approximate_date"],
                      tuple(row.get("recall_cues", [])), chunks(row["memory_text"]),
                      tuple(p for p in row.get("participants", []) if isinstance(p,str) and p.strip() and p.casefold() not in {"septimus pretorius","doctor pretorius","pretorius","dr. pretorius"}),
                      tuple(p for p in row.get("locations", []) if isinstance(p,str) and p.strip()))
        if event.id in events or not event.speech:
            raise ValueError("invalid event " + event.id)
        events[event.id] = event
        lookup[key(event.title)].add(event.id)
        # Avoid vague cues such as "stove" or "letter". Titles are always indexed.
        for cue in event.cues:
            k = key(cue)
            if len(k.split()) >= 2:
                lookup[k].add(event.id)
    if not PUBLIC <= events.keys():
        raise ValueError("unknown public event")
    unique = {k: next(iter(v)) for k,v in lookup.items() if len(v)==1}
    return MappingProxyType(events), MappingProxyType(unique)

EVENTS, CUES = load()

def count_rules():
    # The same response with many trigger spellings is one route. Distinct
    # sequential narrative turns count separately; generic release does not.
    return {
        "event_opening_routes": len(EVENTS),
        "event_continuation_routes": sum(len(e.speech)-1 for e in EVENTS.values()),
        "event_date_routes": len(EVENTS),
        "event_people_routes": sum(bool(e.people) for e in EVENTS.values()),
        "event_place_routes": sum(bool(e.places) for e in EVENTS.values()),
        "unique_cue_forms": len(CUES),
        "public_event_openings": len(PUBLIC),
        "context_guarded_event_openings": len(EVENTS)-len(PUBLIC),
    }

def date_line(event):
    m = re.fullmatch(r"(\d{4})(?:-(\d{2}))?(?:-\d{2})?", event.date)
    if not m:
        return "I cannot put a reliable date to it."
    year = m[1]
    if m[2] and 1 <= int(m[2]) <= 12:
        return f"I believe it was in {MONTHS[int(m[2])-1]} of {year}. I wouldn't swear to the day."
    return f"In {year}, I think."

def join_names(values):
    if len(values) == 1:
        return values[0]
    return ", ".join(values[:-1]) + " and " + values[-1]

def people_line(event):
    if not event.people:
        return "I cannot be certain who else was there."
    if len(event.people) == 1:
        return "I remember " + event.people[0] + "."
    return "I remember " + join_names(event.people[:4]) + ". There may have been others."

def place_line(event):
    if not event.places:
        return "The place is less distinct in my memory than the incident."
    return event.places[0].rstrip(".") + ". That is where I remember it."

class ArchiveRecall:
    def __init__(self):
        self.active = None
        self.position = 0
        self.told = {}
        self.blocked = set()

    def clear(self):
        self.active = None
        self.position = 0

    def eligible(self, visit, event, previous, depth, prior):
        if event.id in self.blocked:
            return False
        if event.id in PUBLIC:
            return True
        if visit.trust < 4:
            return False
        # Context must come from actual dialogue, not a claim to be trusted.
        return bool((previous and depth > 0 and (event.id in previous.events or event.episode in EPISODE_TOPICS.get(previous.id, ())))
                    or (prior and prior.episode == event.episode and self.position > 0))

    def emit(self, visit, raw, event, act, line, start, expose=True):
        visit.bank_topic = visit.film_active = visit.habit = visit.ordinary_topic = None
        visit.reference_focus = visit.observations = visit.dispute = visit._last_gambit = None
        visit.private_focus = None
        visit.private_depth = 0
        visit._quiet_available = False
        visit._used_followups.clear()
        reply,trace = visit._emit(raw,line,None,"autobiographical recollection",start)
        trace.update(route="archive_recall", recall_act=act,
                     retrieved=[f"event:{event.id}:{act}:{self.position}"] if expose and event else [],
                     trust=visit.trust, covered=[0], unhandled=[])
        return reply,trace

    def handle(self, visit, raw, body, previous, depth, start):
        prior = EVENTS.get(self.active)
        if HYPOTHETICAL.match(body):
            self.clear()
            return None
        if prior and RELEASE.fullmatch(body):
            self.clear()
            return self.emit(visit,raw,prior,"release","Quite. We needn't go into it again.",start)
        if prior and PRESS.fullmatch(body):
            self.blocked.add(prior.id)
            visit.trust=max(0,visit.trust-2)
            self.clear()
            return self.emit(visit,raw,prior,"pressure","No. I have told you as much as I intend.",start,False)
        if prior and (WHO.fullmatch(body) or WHERE.fullmatch(body)):
            if prior.id not in PUBLIC and visit.trust < 4:
                self.clear()
                return self.emit(visit,raw,prior,"guarded","I think we can leave the particulars there.",start,False)
            act = "people" if WHO.fullmatch(body) else "place"
            line = people_line(prior) if act == "people" else place_line(prior)
            return self.emit(visit,raw,prior,act,line,start)
        if prior and DATE.fullmatch(body):
            return self.emit(visit,raw,prior,"date",date_line(prior),start)
        if prior and (MORE.fullmatch(body) or REPEAT.fullmatch(body)):
            if prior.id in self.blocked or (prior.id not in PUBLIC and visit.trust < 4):
                self.clear()
                return self.emit(visit,raw,prior,"guarded","I think that will do for now.",start,False)
            if REPEAT.fullmatch(body):
                self.position=0
                self.told[prior.id]=self.told.get(prior.id,0)+1
            elif self.position+1 >= len(prior.speech):
                self.clear()
                return self.emit(visit,raw,prior,"end","That is about as much of it as I remember.",start)
            else:
                self.position+=1
            return self.emit(visit,raw,prior,"detail",prior.speech[self.position],start)
        # An invitation for an example may recall a real story without the
        # listener knowing its editorial title. It never chooses guarded
        # material by episode alone; only public anchors enter this pool.
        if previous and EXAMPLE.fullmatch(body):
            linked = [EVENTS[eid] for eid in previous.events if eid in PUBLIC]
            if not linked:
                linked = [e for e in EVENTS.values() if e.id in PUBLIC and
                          e.episode in EPISODE_TOPICS.get(previous.id, ())]
            linked = [e for e in linked if e.id not in self.blocked]
            if linked:
                target = min(linked,key=lambda e:self.told.get(e.id,0))
                self.active=target.id
                self.position=0
                self.told[target.id]=self.told.get(target.id,0)+1
                return self.emit(visit,raw,target,"example",target.speech[0],start)
        request=REQUEST.fullmatch(body)
        target=EVENTS.get(CUES.get(key(request["cue"]))) if request else None
        if not target:
            self.clear()
            return None
        if not self.eligible(visit,target,previous,depth,prior):
            self.clear()
            return self.emit(visit,raw,target,"guarded","I don't think I care to discuss that just now.",start,False)
        self.active=target.id
        self.position=0
        self.told[target.id]=self.told.get(target.id,0)+1
        return self.emit(visit,raw,target,"opening",target.speech[0],start)
