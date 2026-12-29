"""Opt-in conversational entry and release of a sensory comparison.

Questions enter the existing comparison lifecycle, rather than a second state
machine. A completed impression or preference permits one adjacent closure.
"""
import re
from pach_sensory_comparison import SensoryComparisonVisit, DOMAINS
from pach_observation import _QUOTED

COMPARISON_CONVERSATION = "hybrid-integrated-comparison-conversation-offline"
QUESTIONS = {
    "cup": r"(?:does|can|could) (?:the (?:cup|china|earthenware)|the material of the cup) (?:make a difference to|affect|change) (?:the taste of tea|how the tea tastes)\?",
    "paper": r"(?:does|can|could) (?:the surface of the paper|the paper|the texture of the paper) (?:make a difference to|affect|change) (?:the colou?r of the ink|how dark the ink looks)\?",
    "room": r"(?:does|can|could) (?:the furnishings of a room|the furniture in a room|the room) (?:make a difference to|affect|change) (?:how clearly a voice is heard|the clarity of a voice)\?",
}
_RELEASE = r"i (?:would rather leave|think i shall leave) the (?:comparison|question) there[.!]?"
_TEA = r"i (?:think i shall|would rather) simply enjoy my tea[.!]?"

def question_domain(raw):
    if not _QUOTED.search(raw):
        for domain, pattern in QUESTIONS.items():
            if re.fullmatch(pattern, raw, re.I):
                return domain
    return None

def closure_line(raw, domain):
    if _QUOTED.search(raw):
        return None
    if domain == "cup" and re.fullmatch(_TEA, raw, re.I):
        return "By all means. There is no obligation to turn one's tea into a scientific inquiry."
    if re.fullmatch(_RELEASE, raw, re.I):
        return "Very well. We needn't pursue the comparison any further."
    return None

class ComparisonConversationVisit(SensoryComparisonVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._comparison_release = None

    def turn(self, text):
        pending, self._comparison_release = self._comparison_release, None
        prior = self._question_binding()
        raw = text.strip().replace("’", "'")
        reply, trace = super().turn(text)
        route = trace.get("route")
        if route in ("sensory_comparison_unmeasured_result", "sensory_comparison_preference"):
            self._comparison_release = (self._question_binding(), trace["comparison_domain"])
            return reply, trace
        if not (route == "repair" and trace.get("calls") == 0
                and self.history[-1] == (text.strip(), reply)):
            return reply, trace
        domain = question_domain(raw)
        if domain:
            stage = "question"
            line = DOMAINS[domain][4]
        elif pending and pending[0] == prior:
            domain = pending[1]
            line = closure_line(raw, domain)
            stage = "release"
        else:
            return reply, trace
        if line is None:
            return reply, trace
        self.history[-1] = (text.strip(), line)
        trace.update(route="comparison_conversation_" + stage, superseded_route="repair",
                     retrieved=["comparison_conversation:" + domain + ":" + stage],
                     covered=[0], unhandled=[], answer_source="authored_conversation",
                     comparison_domain=domain, verified_fact=False, cause_confirmed=False,
                     measurement_verified=False, commitment_created=False, physical_action=False)
        if stage == "question":
            self._comparison_receipt = (self._question_binding(), domain, "opening")
        return line, trace
