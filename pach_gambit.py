"""Distinct conversational gambits, opt-in; authored interpretations, not memories."""
import re
from time import perf_counter
from pach_character import CharacterVisit, CHARACTER_MODE, DISPOSITIONS, _INITIATE, _EXIT

GAMBIT_MODE = "hybrid-gambit"
# Topic introductions must work in the absence of an antecedent question.
GAMBITS = {
    "music": ("I've been thinking about music. I wonder whether you prefer a good performance to a familiar tune.",
              "Music is an agreeable occupation for the evening. What do you like to hear?"),
    "literature": ("Tell me, do you ever find the villain of a novel more interesting than its hero?",
                   "I have a weakness for books that leave a little work for the reader. Do you read much?"),
    "ambition": ("There is a subject that interests me: the difference between an ambition and a mere appetite for success.",
                 "I find myself rather more interested in what men intend to do than in what they have already done."),
    "evidence": ("There is something I find quite irresistible about an experiment that refuses to behave as expected.",
                 "A curious observation is worth discussing before anyone undertakes to explain it."),
}
_CHANGE = re.compile(r"(?:let(?: us|['’]s) talk about something else|(?:can|could|may) we (?:talk about something else|change (?:the )?subject)|another subject(?:, please)?|something else(?:, please)?)\s*[.!?]?", re.I)
_YIELD = re.compile(r"(?:i(?: have|['’]ve) nothing (?:else|more) to say|i(?: am|['’]m) at a loss for a subject|the conversation is yours|you choose|your turn to choose)\s*[.!?]?", re.I)
_REFUSAL = re.compile(r"(?:i(?: would|['’]d) rather not(?: discuss (?:that|it))?|not that subject(?:, please)?|i(?: am|['’]m) not interested in (?:that|it))\s*[.!?]?", re.I)


class GambitVisit(CharacterVisit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode != GAMBIT_MODE:
            raise ValueError(mode)
        super().__init__(individual, visitor, CHARACTER_MODE, generator, native)
        self._gambits_used = set()
        self._declined = set()
        self._last_gambit = None

    def _choose_subject(self, text, start, reason):
        active = self._active_disposition
        excluded = self._gambits_used | self._declined | set(self._used)
        if active:
            excluded.add(active.key)
        # Prefer a fresh subject. If all are exhausted, acknowledge instead
        # of repeating a gambit or pretending to have an endless agenda.
        for key, lines in GAMBITS.items():
            if key not in excluded:
                d = next(d for d in DISPOSITIONS if d.key == key)
                self._gambits_used.add(key)
                self._used_followups.clear()
                self._last_gambit = key
                reply, trace = self._emit(text, lines[0], d, reason, start)
                trace["route"] = "authored_gambit"
                return reply, trace
        self._used_followups.clear()
        self._last_gambit = None
        return self._emit(text, "I seem to have exhausted my repertoire for the moment.", None,
                          "no fresh authored subject", start)

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        if self._last_gambit and _REFUSAL.fullmatch(text):
            self._declined.add(self._last_gambit)
            self._last_gambit = None
            self._used_followups.clear()
            return self._emit(text, "Very well. I won't insist.", None, "gambit declined", start)
        if _CHANGE.fullmatch(text):
            if self._active_disposition:
                self._declined.add(self._active_disposition.key)
            return self._choose_subject(text, start, "explicit subject change")
        if _INITIATE.fullmatch(text) or _YIELD.fullmatch(text):
            return self._choose_subject(text, start, "visitor yielded subject choice")
        self._last_gambit = None
        # A request to stop is not permission to start another topic.
        if _EXIT.fullmatch(text):
            self._used_followups.clear()
            return self._emit(text, "Very well. We can leave it there.", None, "topic released", start)
        return super().turn(text)
