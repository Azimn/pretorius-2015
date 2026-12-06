"""Two ordinary conversation packets; opt-in, zero inference, no durable writes."""
from dataclasses import dataclass
import re
from time import perf_counter

from pach import BEHAVIORS
from pach_integrated import IntegratedVisit, OFFLINE

ORDINARY = "hybrid-integrated-ordinary-offline"
_GREET = next(r for r in BEHAVIORS if r.id == "hospitality.greet")
_SPLIT = re.compile(r"(?<=[.!?])\s+|;\s*")
_QUOTE = re.compile(r'["“”‘]|(?<!\w)\'|(?<=\w)\'(?=$|\s|[,.!?])')
_FATIGUE = re.compile(
    r"(?:i (?:am|feel|have been) (?:rather |quite |simply |a little |very )?"
    r"(?:tired|weary|exhausted|worn out)(?: (?:today|tonight|this evening|after [^;.!?]+))?"
    r"|i (?:have |have had |had |have just had |have just come from |have come from )"
    r"(?:a|an) (?:rather |very |particularly )?(?:long|tiring|exhausting|wearying) "
    r"(?:day|morning|afternoon|evening|journey))(?:\.)?", re.I)
_INVITE = re.compile(
    r"(?:(?:my|our|an?|the) [\w -]{1,42}|he|she|they) (?:has |have )?"
    r"(?:invited|asked) me to (?:join (?:him|her|them) for )?"
    r"(?:dinner|supper|luncheon|tea|lunch|a meal)[.,]?", re.I)
_OBLIGED = re.compile(
    r"(?:but |yet |still )?i (?:feel (?:rather |quite )?(?:obliged|bound)|"
    r"suppose i (?:ought|have|shall have|am expected)|think i (?:ought|have|am expected))"
    r" to (?:accept|go|attend|say yes|go along)\.?$", re.I)
_INVITE_COMMA = re.compile(r",?\s+(?=but i |yet i |still i )", re.I)
_LEAVE = re.compile(
    r"(?:please )?(?:leave|drop) (?:it|that|the subject)(?: there| alone)?(?:,? please)?[.!]?", re.I)
_VETO = re.compile(
    r"\b(?:instead|nor|although|unless|despite|because|whether|or|if|"
    r"don't|didn't|won't|can't|cannot|never|not)\b", re.I)


@dataclass(frozen=True)
class Rejoinder:
    key: str
    accepts: re.Pattern
    speech: str


def rule(key, pattern, speech):
    return Rejoinder(key, re.compile(pattern, re.I), speech)


_CONTINUE = {
    "fatigue": (
        rule("not_ill", r"(?:i am not ill,? (?:only|merely|just) tired|"
             r"(?:it is not illness|i am not ill)\. i have been on my feet (?:all day|since [a-z]+))\.?",
             "I didn't propose to diagnose you. Sit down."),
        rule("rest", r"(?:a (?:little rest|few minutes)(?: here)? (?:will|would) do me good|"
             r"i (?:only|just) need (?:a minute|to rest|a little rest))\.?",
             "Then take a few. You needn't fill them."),
    ),
    "invitation": (
        rule("no_quarrel", r"(?:there is no quarrel between us|we (?:have not|haven't) quarrelled"
             r"|i have nothing against (?:him|her|them))\.?",
             "Quite. Declining an invitation isn't the same thing as declaring a quarrel."),
        rule("send_note", r"i (?:could|might|shall|could just|think i shall) (?:send|write) "
             r"(?:a|him a|her a|them a) (?:brief |short |polite )?(?:note|letter)\.?",
             "Yes. A short refusal is kinder than a long excuse."),
    ),
}
_OPEN = {
    "fatigue": ("Take a chair. You needn't make conversation at once.",
                "Sit down a moment. The conversation can wait."),
    "invitation": ("An invitation needn't amount to a summons.",
                   "One can decline without renouncing an acquaintance."),
}


def opener(text):
    clauses = _SPLIT.split(text, maxsplit=2)
    greeting = len(clauses) > 1 and re.fullmatch(_GREET.pattern, clauses[0], re.I)
    if greeting:
        clauses = clauses[1:]
    body = " ".join(clauses)
    if _VETO.search(body):
        return None
    if _FATIGUE.fullmatch(body):
        return "fatigue", bool(greeting)
    pieces = _INVITE_COMMA.split(body, maxsplit=1)
    if len(pieces) == 1:
        pieces = _SPLIT.split(body, maxsplit=1)
    if len(pieces) == 2 and _INVITE.fullmatch(pieces[0]) and _OBLIGED.fullmatch(pieces[1]):
        return "invitation", bool(greeting)
    return None


class OrdinaryVisit(IntegratedVisit):
    """A reply-bound packet closes when the visitor makes another move.

    Store no asserted external fact. A scoped declaration may extend the
    packet, but it cannot start one, and unrelated turns cannot reach back in.
    """

    def __init__(self, individual, visitor):
        super().__init__(individual, visitor, OFFLINE)
        self.ordinary_topic = None
        self._said = set()
        self._opens = {}

    def _packet_emit(self, text, spoken, topic, name, start):
        self._last_gambit = None
        self._used_followups.clear()
        reply, trace = self._emit(text, spoken, None, "ordinary " + name, start)
        trace["route"] = f"ordinary_{'opener' if name == 'opening' else 'rejoinder'}"
        trace["retrieved"] = [f"ordinary:{topic}:{name}"]
        return reply, trace

    def turn(self, text):
        text = text.strip()
        normalized = text.replace("’", "'")
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        previous, self.ordinary_topic = self.ordinary_topic, None
        if previous and _LEAVE.fullmatch(normalized):
            return self._packet_emit(text, "Very well. We can leave it there.", previous, "closure", start)
        if "?" not in text and not _QUOTE.search(normalized):
            match = opener(normalized)
            if match:
                topic, greeting = match
                self.ordinary_topic = topic
                self._said.clear()
                n = self._opens.get(topic, 0)
                self._opens[topic] = n + 1
                line = _OPEN[topic][n % len(_OPEN[topic])]
                if greeting:
                    line = "Good evening. " + line
                return self._packet_emit(text, line, topic, "opening", start)
            for branch in _CONTINUE.get(previous, ()):
                if branch.key not in self._said and branch.accepts.fullmatch(normalized):
                    self._said.add(branch.key)
                    self.ordinary_topic = previous
                    return self._packet_emit(text, branch.speech, previous, branch.key, start)
        return super().turn(text)
