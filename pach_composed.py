"""Opt-in clause composition for PACH; original pilot remains the control."""
import re
from time import perf_counter
from pach import BEHAVIORS, Visit

COMPOSED_MODES = ("hybrid-composed", "hybrid-composed-offline")
# Only independent, punctuated opening acts. Not a general sentence parser.
_OPENERS = tuple(b for b in BEHAVIORS if b.id in ("hospitality.greet", "hospitality.seat"))
_SPLIT = re.compile(r"^([^.!?]+[.!?])\s+(.+)$", re.S)
_INDEPENDENT = re.compile(r"^(?:I\b|I['’]|My\b|We\b|Our\b|The\b|What\b|Why\b|How\b|Do\b|Did\b|Have\b|Would\b|Could\b|Can\b|May\b|Is\b|Are\b)", re.I)
# Do not route a second seating/greeting act separately or interpret quoted speech.
_UNSAFE = re.compile(r'["“”]|(?:^|\b)(?:not really|only joking|never mind|forget that|on second thought|rather not|instead|actually|no,|but|unless|if)\b', re.I)
_ASSISTANT = re.compile(r"\bi(?:['’]m| am) here to (?:help|assist)\b", re.I)


def split_opening(text):
    match = _SPLIT.fullmatch(text)
    if not match:
        return None
    first, rest = match.groups()
    if not _INDEPENDENT.match(rest) or _UNSAFE.search(rest):
        return None
    # Ambiguous additional sentences stay on the existing whole-turn path.
    if re.search(r"[.!?]\s+\S", rest):
        return None
    for behavior in _OPENERS:
        if re.fullmatch(behavior.pattern, first, re.I):
            if any(re.fullmatch(b.pattern, rest, re.I) for b in _OPENERS):
                return None
            return behavior, rest
    return None


class ComposedVisit(Visit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode not in COMPOSED_MODES:
            raise ValueError(mode)
        super().__init__(individual, visitor,
                         "hybrid" if mode == "hybrid-composed" else "hybrid-offline",
                         generator, native)
        self._opening = None

    def _remember(self, text, turn):
        # Keep the original whole-turn memory admission boundary. A split
        # clause cannot install a report that the whole turn would reject.
        if self._opening is not None:
            return None
        return super()._remember(text, turn)

    def _call(self, text, guides, report, trace):
        if self._opening is not None:
            guides = [*guides,
                      "The opening social act is already answered by the Doctor: "
                      + self._opening.words
                      + " Respond only to the remaining visitor utterance. Do not greet, "
                        "offer seating, or repeat the opening. Address the new point directly."]
        return super()._call(text, guides, report, trace)

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        parsed = split_opening(text)
        if not parsed:
            reply, trace = super().turn(text)
            # Close the contraction hole without changing the frozen control.
            if trace["route"] == "generated" and _ASSISTANT.search(reply):
                self.history.pop()
                reply = self._fallback()
                self.history.append((text, reply))
                trace["rejected"].append("assistant_register")
                trace["route"] = "repair"
            return reply, trace
        behavior, remaining = parsed
        if self.history and self.history[-1][1].startswith(behavior.words):
            return super().turn(text)
        start = perf_counter()
        self._opening = behavior
        try:
            tail, trace = super().turn(remaining)
        finally:
            self._opening = None
        self.history.pop()
        # An unresolved act is still unresolved. Never claim that an opening
        # alone constitutes a full reply. Use an explicit invitation to continue.
        if (trace["route"] == "repair" or _ASSISTANT.search(tail)
                or tail.casefold().startswith(behavior.words.casefold())):
            if trace["route"] != "repair":
                trace["rejected"].append("composition_overlap_or_assistant_register")
            tail = "Go on."
            tail_route = "repair"
        else:
            tail_route = trace["route"]
        reply = behavior.words + " " + tail
        self.history.append((text, reply))
        trace["retrieved"].insert(0, behavior.id)
        trace["components"] = [
            {"route": "authored", "id": behavior.id, "reply": behavior.words},
            {"route": tail_route, "input": remaining, "reply": tail},
        ]
        trace["route"] = "composed"
        trace["reason"] = "independent opening plus residual; " + trace["reason"]
        trace["elapsed_ms"] = round((perf_counter() - start) * 1000, 2)
        return reply, trace
