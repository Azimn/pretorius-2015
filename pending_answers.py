"""Opt-in, session-local answer handling for questions actually asked."""
import re


_ASKED = (
    ("location", re.compile(r"(?:^|[.!]\s*)where did you last have it\?\s*$", re.I)),
    ("sighting", re.compile(r"(?:^|[.!]\s*)what did you see\?\s*(?:something good, i hope\.)?\s*$", re.I)),
)
_PREP = r"at|in|under|behind|beside|near|inside|outside|on|beneath"
_OBJECT = r"[a-z][a-z '-]{0,75}"
_LOCATION = re.compile(rf"(?:(?:it|that) was |i (?:last )?(?:saw|had|left) it )?(?P<place>(?:{_PREP}) (?:a|an|the|my|some) {_OBJECT})", re.I)
_SIGHT = re.compile(rf"(?:i saw|there was|there were) (?P<thing>(?:a|an|the|two|three|some) {_OBJECT})", re.I)
_CORRECTION = re.compile(r"(?:no|actually|rather),\s*(.+)", re.I)
_UNCERTAIN = re.compile(r"\b(?:might|maybe|perhaps|probably|possibly|guess|think|believe|suppose|if|could|may|said|says|apparently)\b", re.I)
_NEGATIVE = re.compile(r"\b(?:no|not|never|none|nothing|n't)\b|n[’']t\b", re.I)
_UNSAFE_PHRASE = re.compile(r"\b(?:and|or|but|while|although|was|were|said|says|that|which|he|she|they|you|we)\b", re.I)


def _phrase(match, group):
    if not match:
        return None
    value = match[group]
    if len(value.split()) > 12 or _UNSAFE_PHRASE.search(value):
        return None
    return value[:1].lower() + value[1:]


def _visitor_view(value):
    return re.sub(r"\bmy\b", "your", value, flags=re.I)


def _cap(value):
    return value[:1].upper() + value[1:]


def _first_statement(text):
    m = re.match(r"^\s*([^.!?;]+)([.!?;]|$)", text)
    if not m or m[2] == "?":
        return None
    return m[1].strip()


class PendingAnswers:
    """One immediate answer and at most one explicit correction; no world writes."""

    def __init__(self):
        self.pending = None
        self.previous = None

    def observe(self, spoken):
        self.pending = next((key for key, pattern in _ASKED if pattern.search(spoken)), None)

    def answer(self, text):
        pending, self.pending = self.pending, None
        prior, self.previous = self.previous, None
        if len(text) > 240 or "?" in text:
            return None
        first = _first_statement(text)
        if not first:
            return None
        correction = _CORRECTION.fullmatch(first)
        if correction and prior == "location":
            value = _phrase(_LOCATION.fullmatch(correction[1]), "place")
            if value:
                return (f"{_cap(_visitor_view(value))}, then. I had the place wrong.",
                        {"kind": "pending_correction", "question": prior})
            return None
        if pending is None:
            return None
        if pending == "sighting" and re.fullmatch(r"i (?:did not|didn't) see anything|i saw nothing", first,re.I):
            return ("Nothing at all? Then tell me what made you wait.",
                    {"kind": "pending_answer", "question": pending, "record": "negative"})
        if _UNCERTAIN.search(text) or _NEGATIVE.search(text):
            # An uncertain answer must not become a definite observation.
            # Only greet a direct uncertainty statement, not an arbitrary pivot.
            if pending == "location" and re.match(r"^(?:it (?:might|may|could) be|i (?:am not sure|don't know) (?:where|if))\b", first, re.I):
                return ("A possibility, then. Where did you last see it for certain?",
                        {"kind": "pending_uncertain", "question": pending})
            return None
        if pending == "location":
            value = _phrase(_LOCATION.fullmatch(first), "place")
            if value:
                self.previous = pending
                return (f"{_cap(_visitor_view(value))}. That is where I should begin, not where I should conclude.",
                        {"kind": "pending_answer", "question": pending, "record": "visitor_report"})
        if pending == "sighting":
            value = _phrase(_SIGHT.fullmatch(first), "thing")
            if value:
                return (f"{_cap(_visitor_view(value))}? What about it caught your eye?",
                        {"kind": "pending_answer", "question": pending, "record": "visitor_report"})
        return None
