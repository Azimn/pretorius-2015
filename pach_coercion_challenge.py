"""One ordinary choice objection under the already delivered coercion reason."""
import re
from pach_ordinary_reason import OrdinaryReasonVisit
from pach_opinion_challenge import CHALLENGES
from pach_missed_answer import single_statement
from pach_observation import clean

COERCION_CHALLENGE = "hybrid-integrated-coercion-challenge-offline"
TOPIC = "genteel coercion"
_CHOICE = re.compile(r"but (?:he (?:offered|did offer) him a choice|"
                     r"he was given a choice|the gentleman had a choice|"
                     r"he did have a choice)", re.I)

def choice_objection(raw, topic):
    return (topic == TOPIC and single_statement(raw)
            and bool(_CHOICE.fullmatch(clean(raw))))

class CoercionChallengeVisit(OrdinaryReasonVisit):
    def _challenge_for(self, raw, topic):
        original = super()._challenge_for(raw, topic)
        if original is not None:
            return original
        if choice_objection(raw, topic):
            return CHALLENGES[topic][1]
        return None
