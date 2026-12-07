"""Opt-in, local-only practical reply with an evidence thread and scoped rejoinders."""
import re
from time import perf_counter

from pach import Visit

MODE = "hybrid-rejoinder-offline"

_REQUEST = re.compile(
    r"(?:can|could|will|would|might) you (?:please )?(?:help me|lend (?:me )?a hand) "
    r"(?:(?:in|with) )?(?:to )?(?:put(?:ting)?|lift(?:ing)?|mov(?:e|ing)|"
    r"carry(?:ing)?|return(?:ing)?|rais(?:e|ing)|sett(?:ing)?|set)\b (?P<object>[^?!.]+)\?",
    re.I,
)
_OBSERVATION = re.compile(
    r"\b(?:formed|appeared|shifted|changed|moved|darkened|brightened)\b",
    re.I,
)
_QUALIFIER = re.compile(
    r"\b(?:never|no|not|nothing|didn't|might|may|would|could|perhaps|possibly|if|imagine|suppose|"
    r"said|told me|heard|claimed|seems)\b", re.I,
)
_DIRECT_REPEATING = re.compile(
    r"\b(?:i (?:watched|saw|observed|tried|tested)|while i (?:watched|looked))\b", re.I,
)
_REPEAT = re.compile(r"\b(?:same|again|repeated|repeat|second time|freshly cleaned|another time)\b", re.I)
_NEGATIVE_REPEAT = re.compile(r"\b(?:never|did not|didn't|no longer|only imagined|might|perhaps|possibly)\b", re.I)
_RETRACT = re.compile(
    r"\b(?:nothing (?:formed|changed|moved)|"
    r"it (?:never|did not|didn't) (?:mov(?:e|ed)|chang(?:e|ed)|form(?:ed)?|appear(?:ed)?)|"
    r"was there all along|(?:no|never any) (?:change|movement|deposit))\b", re.I,
)
_UNTRUSTED_REPORT = re.compile(
    r"\b(?:said|says|swore|told|heard|wrote|claims?|might|may|could|"
    r"perhaps|possibly|suppose|imagine|if)\b", re.I,
)
_REPEAT_REFERENCE = re.compile(r"\b(?:it|the same|same way|replicated|reproduced)\b", re.I)
_CLOSE = re.compile(
    r"(?:i (?:would|should) rather leave (?:it|that|the [a-z ]+) alone(?: now)?|"
    r"(?:please )?leave (?:it|that|the )? ?(?:subject|matter|point)?(?: there)?(?:, please)?|"
    r"let(?: us|['’]s) leave (?:it|that)(?: there)?)[.!]?", re.I,
)
_NEXT = re.compile(
    r"(?:what (?:would|will|should) you (?:do|try|look at)(?: next| now)?|what next|and now)\?", re.I
)
_BREAK = re.compile(r"(?<=[.?!])\s+")
_QUOTE = re.compile(r'["“”]|(?<![a-z])[\'‘]|(?<=[a-z.!?])[\'’](?=\s|$)', re.I)
_OTHER_QUESTION = re.compile(r"\?")
_TOPIC_PIVOT = re.compile(
    r"\b(?:different subject|change (?:the )?subject|something else|quite another matter|another matter)\b",
    re.I,
)


def _reports_change(statement):
    return (statement.endswith(".") and _OBSERVATION.search(statement)
            and not _QUALIFIER.search(statement) and not _QUOTE.search(statement))


class RejoinderVisit(Visit):
    """An unauthenticated visitor report is conversational context, not canon.

    Only a practical request paired with a direct change report opens the narrow
    evidence thread. It expires after three non-rejoinder turns or an explicit closure.
    """

    def __init__(self, individual, visitor):
        super().__init__(individual, visitor, "hybrid-offline")
        self.evidence = None
        self.window = 0

    def _say(self, text, reply, start, route, act):
        self.history.append((text, reply))
        return reply, {"route": route, "reason": act, "evidence_state": self.evidence,
                       "calls": 0, "recorded": None,
                       "retrieved": [], "rejected": [],
                       "elapsed_ms": round((perf_counter() - start) * 1000, 2)}

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        clauses = _BREAK.split(text)
        if self.evidence and any(_CLOSE.fullmatch(s) for s in clauses):
            self.evidence = None
            self.window = 0
            if not _OTHER_QUESTION.search(text):
                return self._say(text, "Very well. We can leave it there.", start,
                                 "authored_rejoinder", "explicit topic closure")
        if _TOPIC_PIVOT.search(text) or self.window <= 0:
            self.evidence = None
        self.window = max(0, self.window - 1)
        if _REQUEST.fullmatch(clauses[0]) and not _QUOTE.search(text) and not _OTHER_QUESTION.search(" ".join(clauses[1:])):
            # An offer to participate is not a world-action receipt. Don't repeat
            # the details of an unidentified object or assert that we moved it.
            if len(clauses) == 2 and _reports_change(clauses[1]):
                self.evidence, self.window = "reported", 3
                return self._say(text, "I can take one end. Did you see it happen, or only see the result?",
                                 start, "authored_composite", "request + direct change report")
            if len(clauses) == 1:
                return self._say(text, "Certainly. I can take one end.", start, "authored",
                                 "practical request")
            if len(clauses) == 2 and re.search(r"\b(?:sore|aching|tired|unsteady|weak)\b", clauses[1], re.I):
                return self._say(text, "Let me take the heavier end. There's no sense in making it worse.",
                                 start, "authored_composite", "request + physical discomfort")
        if (self.evidence and not _QUOTE.search(text) and not _OTHER_QUESTION.search(text)
                and not _UNTRUSTED_REPORT.search(text)):
            if _RETRACT.search(text):
                self.evidence, self.window = "withdrawn", 3
                return self._say(text, "Then that is not evidence of a change. Better to put the record right before we put a theory in it.",
                                 start, "authored_rejoinder", "visitor withdrew observation")
            if (self.evidence != "withdrawn" and _DIRECT_REPEATING.search(text)
                    and _REPEAT.search(text) and _REPEAT_REFERENCE.search(text)
                    and not _NEGATIVE_REPEAT.search(text)):
                self.evidence, self.window = "reported_repeat", 3
                return self._say(text, "Twice is worth our attention. I'd compare it with another specimen kept under the same conditions.",
                                 start, "authored_rejoinder", "visitor reported direct repeat")
        if self.evidence and _NEXT.fullmatch(text):
            answer = ("I'd correct the record first. There's no use explaining something that did not happen."
                      if self.evidence == "withdrawn" else
                      "I'd keep an unchanged specimen alongside it and make a note of what each one does.")
            return self._say(text, answer, start, "authored_rejoinder", "next step based on live evidence state")
        return super().turn(text)
