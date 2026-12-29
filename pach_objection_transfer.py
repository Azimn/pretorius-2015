"""Topic-scoped ordinary objection shapes after an authenticated reason.

No general word spotting: a standalone, contrast-marked assertion must
match the actor's already delivered reason node. The parent owns custody,
one-use expiry, and the downstream criterion.
"""
import re
from types import MappingProxyType
from pach_coercion_challenge import CoercionChallengeVisit
from pach_opinion_challenge import CHALLENGES
from pach_missed_answer import single_statement
from pach_observation import clean

OBJECTION_TRANSFER = "hybrid-integrated-objection-transfer-offline"
# The content of each assertion is constrained by the active reason.
# These alternatives share the contrast marker, not a universal semantic match.
SHAPES = MappingProxyType({
    "discovery named for its sponsor": r"the sponsor (?:supplied|provided) the (?:money|funds)|the sponsor (?:bought|purchased) the (?:equipment|apparatus)",
    "perfectly obedient experiment": r"it is (?:a )?good(?: thing)? when the experiment agrees|agreement is (?:surely )?a good thing",
    "apprentice who talks back": r"the (?:boy|apprentice) (?:might|could) be (?:wrong|mistaken)",
    "discoveries made by amateurs": r"the professors know more about the subject|(?:a|the) professor has more training",
    "genteel coercion": r"(?:the gentleman|he) had (?:an alternative|some choice)",
    "tall tower as a place to work": r"the (?:view|prospect) (?:justifies the climb|is worth the trouble)",
})
assert SHAPES.keys() == CHALLENGES.keys()

def ordinary_objection(raw, topic):
    shape = SHAPES.get(topic)
    return (shape is not None and single_statement(raw)
            and bool(re.fullmatch(r"but (?:surely )?(?:" + shape + r")", clean(raw), re.I)))

class ObjectionTransferVisit(CoercionChallengeVisit):
    def _challenge_for(self, raw, topic):
        original = super()._challenge_for(raw, topic)
        if original is not None:
            return original
        return CHALLENGES[topic][1] if ordinary_objection(raw, topic) else None
