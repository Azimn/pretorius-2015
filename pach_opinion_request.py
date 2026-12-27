"""Recover explicit opinion questions without broad semantic matching.

The title is matched as a complete phrase. No newly authored stance,
visitor fact, commitment or consent is inferred.
"""
import re
from pach_opinion_acknowledgment import OpinionAcknowledgmentVisit
from pach_opinions500 import BANK
from pach_motive_reciprocal import single_question

OPINION_REQUEST = "hybrid-integrated-opinion-request-offline"

def title_key(text):
    text = " ".join(text.casefold().replace("’", "'").split())
    return re.sub(r"^(?:a|an|the) ", "", text)

_TITLES = {title_key(card.topic): key for key, card in BANK.items()}
assert len(_TITLES) == len(BANK), "nonunique authored titles"
_REQUEST = re.compile(
    r"(?:what are your thoughts (?:on|about)|what is your take on|"
    r"may i ask your opinion (?:of|on|about)|how do you regard) (?P<title>.+)\?",
    re.I,
)

def opinion_request(raw):
    """Return an exact authored key only for a complete explicit question."""
    raw = raw.strip()
    if not single_question(raw):
        return None
    match = _REQUEST.fullmatch(raw)
    if not match:
        return None
    return _TITLES.get(title_key(match["title"]))

class OpinionRequestVisit(OpinionAcknowledgmentVisit):
    def turn(self, text):
        raw = text.strip()
        reply, trace = super().turn(text)
        if not (trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        key = opinion_request(raw)
        if key is None:
            return reply, trace
        card = BANK[key]
        self.history[-1] = (raw, card.speech)
        # Same live topic state as the existing exact card route.
        self.bank_topic = key
        self.bank_used = {"exact"}
        self.film_active = self.habit = self.ordinary_topic = None
        self.reference_focus = self.observations = self.dispute = self._last_gambit = None
        self._quiet_available = False
        self._used_followups.clear()
        self._active_disposition = None
        self._missed_answer = None
        self._opinion_ack = (self._question_binding(), key, frozenset(self.bank_used))
        trace.update(route="opinion500", superseded_route="repair",
                     retrieved=[card.id + ":request_paraphrase"],
                     covered=[0], unhandled=[], voice="original inferred Pretorius opinion",
                     reason="exact authored title in explicit opinion request",
                     verified_fact=False, durable_preference=False,
                     commitment_created=False)
        return card.speech, trace
