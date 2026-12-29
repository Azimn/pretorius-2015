"""One specific objection to an actually delivered authored reason."""
import re
from types import MappingProxyType
from pach_opinion_reason import OpinionReasonVisit, REASONS
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

OPINION_CHALLENGE = "hybrid-integrated-opinion-challenge-offline"
CHALLENGES = MappingProxyType({
    "discovery named for its sponsor": (
        r"(?:but )?the sponsor (?:paid for|financed) the apparatus",
        "Let him have the credit for financing it, by all means. I am not convinced that a receipt is a scientific paper."),
    "perfectly obedient experiment": (
        r"but (?:surely )?agreement (?:is|must be) a good result",
        "If the experiment was free to contradict us, yes. Otherwise we have merely paid for an echo."),
    "apprentice who talks back": (
        r"but the apprentice (?:might|could) be mistaken",
        "Then let us examine his objection. I have been known to make a mistake myself, though I try not to make a habit of it."),
    "discoveries made by amateurs": (
        r"but professors (?:have more training|are better trained)",
        "Training is an excellent thing. It entitles a man to make a better observation, not to have a poor one accepted."),
    "genteel coercion": (
        r"but he (?:offered|gave him) a choice",
        "Did he? I should like to see what happened when the other gentleman chose the less agreeable alternative."),
    "tall tower as a place to work": (
        r"but the view (?:is|must be) worth the stairs",
        "For the man looking out of the window, perhaps. Ask the fellow carrying a crate of glassware whether he shares your enthusiasm."),
})
assert set(CHALLENGES) <= REASONS.keys()

def opinion_challenge(raw, topic):
    entry = CHALLENGES.get(topic)
    if entry is None or not single_statement(raw):
        return None
    pattern, line = entry
    return line if re.fullmatch(pattern, clean(raw), re.I) else None

class OpinionChallengeVisit(OpinionReasonVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._reason_challenge = None

    def _challenge_for(self, raw, topic):
        return opinion_challenge(raw, topic)

    def turn(self, text):
        raw = text.strip()
        prior = self._question_binding()
        pending, self._reason_challenge = self._reason_challenge, None
        reply, trace = super().turn(text)
        # Only the actual reason delivery opens the transient node.
        if (trace.get("route") == "opinion_reason" and self.bank_topic in CHALLENGES
                and reply == REASONS[self.bank_topic]):
            self._reason_challenge = (self._question_binding(), self.bank_topic)
        if not (pending and pending[0] == prior and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)):
            return reply, trace
        topic = pending[1]
        line = self._challenge_for(raw, topic)
        if line is None:
            return reply, trace
        self.history[-1] = (raw, line)
        self._missed_answer = None
        # Close the short node. No fact, assent, permission, or repeat budget.
        trace.update(route="opinion_challenge", superseded_route="repair",
                     retrieved=[BANK[topic].id+":reason_challenge"], covered=[0], unhandled=[],
                     basis_reply=prior[2][1], topic=topic, visitor_claim=raw,
                     verified_fact=False, durable_preference=False, commitment_created=False,
                     assent_inferred=False)
        return line, trace
