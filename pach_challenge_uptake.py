"""Close a delivered challenge response on explicit uptake or continued dissent."""
import re
from types import MappingProxyType
from pach_opinion_challenge import OpinionChallengeVisit, CHALLENGES
from pach_opinion_acknowledgment import opinion_acknowledgment
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

CHALLENGE_UPTAKE = "hybrid-integrated-challenge-uptake-offline"

# These are original public fictional speech, not statements of agreement.
_UNDERSTANDING = MappingProxyType({
    "discovery named for its sponsor": "Quite. Let us keep the two accounts separate.",
    "perfectly obedient experiment": "Quite. A result is rather more interesting than an echo.",
    "apprentice who talks back": "Precisely. His objection can stand on its own merits.",
    "discoveries made by amateurs": "Good. The observation must do the work.",
    "genteel coercion": "Yes. The alternatives are rather more revealing than the invitation.",
    "tall tower as a place to work": "Well, I prefer my glassware to arrive in one piece.",
})

def challenge_uptake(raw, topic):
    """Recognize a specific social move, not a durable belief or concession."""
    if topic not in CHALLENGES or not single_statement(raw):
        return None
    if re.fullmatch(r"i (?:am still|remain) not convinced|i'm still not convinced|i still disagree", clean(raw), re.I):
        return "continued_dissent", "Then we differ. Repeating the argument will scarcely improve it."
    uptake = opinion_acknowledgment(raw)
    if uptake is None:
        return None
    kind, _ = uptake
    if kind == "understanding":
        return kind, _UNDERSTANDING[topic]
    if kind == "distinction":
        return kind, "It is a useful distinction. We need not make a ceremony of it."
    if kind == "novel_perspective":
        return kind, "A change of vantage point is sometimes all one requires."
    return None


class ChallengeUptakeVisit(OpinionChallengeVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._challenge_uptake = None

    def turn(self, text):
        raw = text.strip()
        prior = self._question_binding()
        pending, self._challenge_uptake = self._challenge_uptake, None
        reply, trace = super().turn(text)
        topic = trace.get("topic")
        if (trace.get("route") == "opinion_challenge" and topic in CHALLENGES
                and reply == CHALLENGES[topic][1]):
            self._challenge_uptake = (self._question_binding(), topic)
        if not (pending and pending[0] == prior and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)):
            return reply, trace
        topic = pending[1]
        result = challenge_uptake(raw, topic)
        if result is None:
            return reply, trace
        kind, line = result
        self.history[-1] = (raw, line)
        self._missed_answer = None
        trace.update(route="challenge_uptake", superseded_route="repair",
                     retrieved=[BANK[topic].id+":challenge_uptake:"+kind],
                     covered=[0], unhandled=[], basis_reply=prior[2][1],
                     topic=topic, uptake_kind=kind, verified_fact=False,
                     durable_preference=False, commitment_created=False,
                     assent_inferred=False)
        return line, trace
