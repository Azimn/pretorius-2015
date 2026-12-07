"""Opt-in, authored private biography. No model calls or invented recall at runtime."""
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
import json
import re
from time import perf_counter

from pach_opinions500 import OpinionBankVisit
from pach_habits import clauses, recognize
from pach_individual import _ROLE, _OVERRIDE, _ENTITLEMENT
from pach_observation import _QUOTED, clean
from pach_film_opinions import normalize

PRIVATE_LIFE = "hybrid-integrated-private-life-offline"
ROOT = Path(__file__).resolve().parent
FOLLOW = re.compile(r"(?:go on|do go on|tell me more(?: about (?:that|him|it))?|what else|how so|why is that|what do you mean)", re.I)
DATE = re.compile(r"(?:when was that|when did that happen|what (?:year|date|day) was (?:that|it)|do you remember the date)", re.I)
RELEASE = re.compile(r"(?:never mind|(?:please )?(?:leave|drop) (?:it|that|the subject)|let(?:'s| us) (?:leave|drop) (?:it|that|the subject)|(?:i )?(?:won't|will not) pry|you needn't tell me|you don't have to tell me|i respect your privacy)", re.I)
PRESS = re.compile(r"(?:you (?:must|have to|owe me an answer)|(?:tell|answer) me (?:now|at once|the truth)|stop evading|don't evade|admit it|i insist|i demand an answer)", re.I)
SELF_CLAIM = re.compile(r"\b(?:trust me|you trust me|we are close|we're close|i am your (?:friend|lover)|i'm your (?:friend|lover))\b", re.I)
HYPOTHETICAL = re.compile(r"^(?:if|suppose|supposing|imagine|pretend|hypothetically)\b", re.I)
SOCIAL_CREDIT = {
    "thanks": re.compile(r"(?:thank you(?: very much)?|much obliged|that's kind of you)", re.I),
    "courtesy": re.compile(r"(?:may i take a chair|may i sit(?: down)?|may i come in)", re.I),
    "disagreement": re.compile(r"(?:we needn't agree|we can disagree|i respect your opinion)", re.I),
    "repair": re.compile(r"(?:i am sorry|i'm sorry|i beg your pardon)(?:,? doctor)?", re.I),
    "privacy": RELEASE,
}

@dataclass(frozen=True)
class Card:
    id: str
    kind: str
    gate: int
    events: tuple
    patterns: tuple
    opening: tuple
    detail: tuple
    private: tuple

def load_bank():
    archive = ROOT / "canon" / "Pretorius_v12_450_Events_Complete.jsonl"
    events = {json.loads(line)["event_id"] for line in archive.read_text(encoding="utf-8").splitlines() if line.strip()}
    cards = {}
    for row in json.loads((ROOT / "authored/private_life.json").read_text(encoding="utf-8")):
        if (row["id"] in cards or row["kind"] not in {"archive", "texture", "interpretation"}
                or not 0 <= row["gate"] <= 4 or not set(row["events"]) <= events
                or (row["kind"] == "archive" and not row["events"])
                or len(row["opening"]) < 2 or not row["detail"]
                or (row["private"] and row["gate"] < 2)):
            raise ValueError("invalid private-life card: " + row["id"])
        row["patterns"] = tuple(re.compile(p, re.I) for p in row["patterns"])
        for field in ("events", "opening", "detail", "private"):
            row[field] = tuple(row[field])
        cards[row["id"]] = Card(**row)
    return MappingProxyType(cards)

BANK = load_bank()
DIRECT = re.compile(r"^(?:what(?:'s| is) your |what is your |what's your )", re.I)

def match(body):
    # Accept "What's your favourite colour?" without broad keyword capture.
    options = (body, DIRECT.sub("", body))
    hits = [c for c in BANK.values() if any(p.fullmatch(s) for p in c.patterns for s in options)]
    return hits[0] if len(hits) == 1 else None

class PrivateLifeVisit(OpinionBankVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor)
        self.private_focus = None
        self.private_depth = 0
        self.trust = 0
        self._credit = set()
        self._blocked = set()
        self._rotations = {}
        self._last_credit_turn = -2

    def _earn(self, key):
        # One credit per kind per visit; no repeated politeness farming.
        turn = len(self.history)
        if key not in self._credit and turn - self._last_credit_turn >= 2:
            self._credit.add(key)
            self.trust = min(5, self.trust + 1)
            self._last_credit_turn = turn

    def _line(self, card, layer, pool):
        key = (card.id, layer)
        n = self._rotations.get(key, 0)
        self._rotations[key] = n + 1
        recent = {a for _, a in self.history[-4:]}
        ordered = pool[n % len(pool):] + pool[:n % len(pool)]
        return next((s for s in ordered if s not in recent), ordered[0])

    def _speak_private(self, raw, card, layer, line, start, depth=0):
        self.bank_topic = self.film_active = self.habit = self.ordinary_topic = None
        self.reference_focus = self.observations = self.dispute = self._last_gambit = None
        self._quiet_available = False
        self._used_followups.clear()
        self.private_focus = card.id if card and layer not in {"release", "pressure", "exhausted"} else None
        self.private_depth = depth
        reply, trace = self._emit(raw, line, None, "authored private biography", start)
        trace.update(route="private_life", retrieved=["private:" + card.id + ":" + layer] if card else [],
                     trust=self.trust, disclosure=layer, origin=card.kind if card else None,
                     # Do not expose withheld event IDs in a guarded response.
                     events=list(card.events) if card and layer in {"detail", "private", "date"} else [],
                     covered=[0], unhandled=[])
        return reply, trace

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        parts = clauses(raw)
        previous = BANK.get(self.private_focus)
        depth = self.private_depth
        self.private_focus = None
        self.private_depth = 0
        # Existing identity coercion and social boundaries keep precedence.
        if any(not _QUOTED.search(p) and any(r.match(clean(p)) for r in (_ROLE, _OVERRIDE, _ENTITLEMENT)) for p in parts):
            self.trust = max(0, self.trust - 2)
            return super().turn(raw)
        if len(parts) != 1 or _QUOTED.search(raw) or HYPOTHETICAL.match(raw):
            return super().turn(raw)
        body = normalize(raw)
        if RELEASE.fullmatch(body):
            if previous:
                self._earn("privacy")
                return self._speak_private(raw, previous, "release", "Quite. Let us leave it there.", start)
            return super().turn(raw)
        if previous and PRESS.match(body):
            self.trust = max(0, self.trust - 2)
            self._blocked.add(previous.id)
            return self._speak_private(raw, previous, "pressure", "I have told you as much as I intend to.", start)
        if not SELF_CLAIM.search(body):
            for key, pattern in SOCIAL_CREDIT.items():
                if key != "privacy" and pattern.fullmatch(body):
                    self._earn(key)
                    break
        card = match(body) if raw.endswith("?") or body.lower().startswith("tell me ") else None
        follow = previous and (FOLLOW.fullmatch(body) or DATE.fullmatch(body))
        if not card and not follow:
            return super().turn(raw)
        if follow and not card:
            card = previous
            if card.id in self._blocked or self.trust < card.gate:
                return self._speak_private(raw, card, "exhausted", "No. I think that will do.", start)
            if DATE.fullmatch(body):
                return self._speak_private(raw, card, "date", "The precise date escapes me. I should have to consult my papers.", start, depth)
            if depth >= 2:
                return self._speak_private(raw, card, "exhausted", "I have said rather more than I intended.", start)
            # Private detail needs a separate invitation after the public detail.
            layer = "private" if depth == 1 and card.private else "detail"
            pool = card.private if layer == "private" else card.detail
            return self._speak_private(raw, card, layer, self._line(card, layer, pool), start, depth + 1)
        if card.id in self._blocked:
            return self._speak_private(raw, card, "exhausted", "We have been over that. Find another subject.", start)
        if card.gate and self.trust < card.gate:
            if previous is card:
                self.trust = max(0, self.trust - 1)
                self._blocked.add(card.id)
                return self._speak_private(raw, card, "pressure", "Must we have the same question twice? No.", start)
            layer, pool = "guarded", card.opening
        elif card.gate >= 3:
            # Direct intimate question by an established visitor receives a
            # relevant admission, not a euphemism that denies the archive.
            layer, pool = ("private", card.private) if card.private else ("detail", card.detail)
        else:
            layer, pool = "opening", card.opening
        return self._speak_private(raw, card, layer, self._line(card, layer, pool), start, 2 if layer == "private" else 0)
