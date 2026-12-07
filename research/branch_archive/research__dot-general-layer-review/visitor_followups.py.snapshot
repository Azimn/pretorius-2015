"""Visit-local, source-attributed follow-ups over bounded discourse frames.

No new long-term learning: clear the visit and the reports are gone. The
surface parser deliberately abstains on quotation, modality and complex
clauses rather than treating every mention as a visitor assertion.
"""
from collections import deque
from dataclasses import dataclass
import re

from discourse import ACTION, safe_object


@dataclass(frozen=True)
class Report:
    frame: str
    value: str
    turn: int
    name: str = ""
    relation: str = ""


_RELATIONS = r"mother|father|aunt|uncle|sister|brother|cousin|friend|neighbor|neighbour|wife|husband|daughter|son|colleague"
_PERSON = re.compile(rf"my (?P<role>{_RELATIONS}) (?P<name>[A-Z][a-z]{{1,23}}) (?:is|was) (?:a|an) (?P<value>[a-z][a-z -]{{1,45}})", re.I)
_ACTION = re.compile(r"i (?:have )?([a-z]+) (.+)", re.I)
_ASK = re.compile(r"(?:what did i|(?:do you )?remember what i) ([a-z]+)(?:,? then)?", re.I)
_REQUEST = re.compile(r"(?:then )?(?:please )?tell me what i ([a-z]+)(?:,? at least)?", re.I)
_LOC = re.compile(r"(?:at|in|under|behind|beside|near|inside|outside|on) (?:a|an|the|my|some) [a-z][a-z '-]{1,65}", re.I)
_WHERE = re.compile(r"where did i (find|lose|discover|notice) (?:it|that)", re.I)
_WHO = re.compile(r"(?:and )?(?:what|who) (?:was|is) (she|he|they|[A-Z][a-z]{1,23})", re.I)
_CORRECT = re.compile(r"(?:no|rather|actually),\s*I (?:have )?([a-z]+) (.+?),?\s+not (.+)", re.I)
_SAFE_NP = re.compile(r"(?:a|an|the|my|some) [\w' -]+", re.I)
_UNSAFE = re.compile(r"\b(?:and|or|but|while|then|who|that|which|when|was|were|is|had|has|said|says|told|i|you|we|they|he|she|your)\b", re.I)


def _closed_phrase(text):
    return len(text.split()) <= 9 and safe_object(text) and not _UNSAFE.search(text)


def _view(text):
    return re.sub(r"\bmy\b", "your", text, flags=re.I)


class VisitorFollowups:
    def __init__(self):
        self.reports = deque(maxlen=12)
        self.turn = 0
        self.pending = None
        self.places = deque(maxlen=12)

    def clear(self):
        self.reports.clear()
        self.pending = None
        self.places.clear()

    def handle(self, utterance, turn=None):
        self.turn = self.turn + 1 if turn is None else turn
        pending, self.pending = self.pending, None
        if len(utterance) > 250:
            return None
        text = utterance.strip().rstrip(".?!")
        question = utterance.rstrip().endswith("?")
        active = [r for r in self.reports if self.turn - r.turn <= 12]

        def emit(kind, reply, report=None):
            trace = {"kind": kind, "source": "visitor"}
            if report:
                trace.update(frame=report.frame, source_turn=report.turn)
            return reply, trace

        def remember(report):
            self.reports.append(report)

        # The character's own question licenses the next fragment, not a
        # global match on location-shaped utterances.
        if pending and self.turn - pending.turn == 1 and not question:
            fragment = re.split(r"[.!?;]", text, maxsplit=1)[0]
            if _LOC.fullmatch(fragment) and _closed_phrase(fragment):
                place = fragment[0].lower() + fragment[1:]
                self.places.append((pending, place))
                reply = (f"{_view(place).capitalize()}? Was it put there deliberately?"
                         if pending.frame != "lose" else
                         f"{_view(place).capitalize()}. When did you first notice?")
                return emit("visitor_location", reply, pending)

        where = _WHERE.fullmatch(text)
        if where and question:
            matches = [(r, place) for r, place in self.places
                       if r in active and r.frame == where[1].casefold()]
            if len(matches) == 1 and sum(r.frame == where[1].casefold() for r in active) == 1:
                r, place = matches[0]
                return emit("visitor_recall", f"You said you last had {_view(r.value)} {_view(place)}."
                            if r.frame == "lose" else
                            f"You said you {_PAST[r.frame]} {_view(r.value)} {_view(place)}.", r)

        ask = (_ASK.fullmatch(text) if question else None) or _REQUEST.fullmatch(text)
        if ask:
            verb = ask[1].casefold()
            frame = ACTION.get(verb, (verb, verb))[0]
            reports = [r for r in active if r.frame == frame and not r.name]
            if not reports:
                return None
            past = _PAST[reports[-1].frame]
            values = list(dict.fromkeys(_view(r.value) for r in reports))
            if len(values) != 1:
                return emit("visitor_clarification", f"You mentioned both {values[-2]} and {values[-1]}. Which occasion?")
            r = reports[-1]
            return emit("visitor_recall", f"You told me you {past} {values[0]}.", r)

        who = _WHO.fullmatch(text)
        if who and question:
            ref = who[1].casefold()
            people = {r.name.casefold(): r for r in active if r.name}
            if ref in people:
                r = people[ref]
            elif ref in {"she", "he", "they"}:
                compatible = {
                    "she": {"mother", "aunt", "sister", "wife", "daughter"},
                    "he": {"father", "uncle", "brother", "husband", "son"},
                    "they": set(),
                }
                other = compatible.get({"she": "he", "he": "she"}.get(ref), set())
                candidates = [r for r in people.values() if r.relation not in other]
                if len(candidates) > 1:
                    return emit("visitor_clarification", f"Do you mean {candidates[-2].name} or {candidates[-1].name}?")
                if not candidates:
                    return None
                r = candidates[0]
                # A relation such as 'friend' alone doesn't establish a
                # gendered pronoun. A named query can still retrieve it.
                if ref != "they" and r.relation not in compatible[ref]:
                    return None
            else:
                return None
            article = "an" if r.value[0].casefold() in "aeiou" else "a"
            return emit("visitor_recall", f"You said {r.name} was {article} {r.value}.", r)
        if question:
            return None

        correction = _CORRECT.fullmatch(text)
        action = _ACTION.fullmatch(text)
        if correction:
            frame = ACTION.get(correction[1].casefold())
            if not frame or not all(_SAFE_NP.fullmatch(v) and _closed_phrase(v) for v in correction.groups()[1:]):
                return None
            old = [r for r in active if r.frame == frame[0] and r.value.casefold() == correction[3].casefold()]
            if not old or correction[2].casefold() == correction[3].casefold():
                return None
            for r in old:
                self.reports.remove(r)
            r = Report(frame[0], correction[2], self.turn)
            remember(r)
            return emit("visitor_correction", f"{_view(r.value).capitalize()}, then. I stand corrected.", r)
        if action:
            frame = ACTION.get(action[1].casefold())
            if frame and _SAFE_NP.fullmatch(action[2]) and _closed_phrase(action[2]):
                r = Report(frame[0], action[2], self.turn)
                repeat = any(x.frame == r.frame and x.value.casefold() == r.value.casefold() for x in active)
                remember(r)
                if repeat:
                    return emit("visitor_report", "Yes, you mentioned that. Has anything changed?", r)
                if r.frame in {"find", "lose"}:
                    self.pending = r
                prompt = {
                    "borrow": f"Whatever did you need {_view(r.value)} for?",
                    "lose": f"Where did you last have {_view(r.value)}?",
                    "find": f"Where did you come upon {_view(r.value)}?",
                    "bring": f"May I see {_view(r.value)}?",
                    "buy": f"What drew you to {_view(r.value)}?",
                    "write": f"What set you to writing {_view(r.value)}?",
                }.get(r.frame, f"And what became of {_view(r.value)}?")
                return emit("visitor_report", prompt, r)

        person = _PERSON.fullmatch(text)
        if person and _closed_phrase(person["value"]):
            r = Report("occupation", person["value"], self.turn, person["name"].capitalize(), person["role"].lower())
            remember(r)
            return emit("visitor_report", f"What do you remember most about {r.name}?", r)
        return None


_PAST = {verb: past for verb, past in ACTION.values()}
