"""Bounded, compositional evidence-question recognizer for the offline donor.

Only question constructions over the currently bound claim are admitted.
No topic inference, evidence assertion, or authorization follows from a match.
"""
import re
from pach_evidence_threshold import EvidenceThresholdVisit, threshold_reply, _CRITERIA

EVIDENCE_INTENT = "hybrid-integrated-evidence-intent-offline"
_MODAL = r"(?:would|might|could|should)"
_EVIDENCE = r"(?:evidence|proof|observations?|records?|findings?)"
_PERSUADE = r"(?:convince|persuade|satisfy)"
_REQUIRE = r"(?:need|require|want)"
_ESTABLISH = r"(?:establish|verify|prove|demonstrate|confirm)"
_DEICTIC = r"(?:it|that|this|the (?:claim|report|account|finding|question|matter|result))"
# Anchored grammar: no embedded utterances, negation, external objects or agents.
_PATTERNS = tuple((label, re.compile(expr, re.I)) for label,expr in (
    ("persuasion", rf"what(?: (?:sort|kind|type) of {_EVIDENCE}| {_EVIDENCE})? {_MODAL} {_PERSUADE} you"),
    ("requirement", rf"what(?: (?:sort|kind|type) of {_EVIDENCE}| {_EVIDENCE})? {_MODAL} you {_REQUIRE}(?: (?:as {_EVIDENCE}|to see|to {_ESTABLISH} {_DEICTIC}))?"),
    ("credibility", rf"what {_MODAL} make (?:this|that|the) (?:report|account|claim|finding|result) (?:credible|convincing|persuasive|reliable)"),
    ("missing", rf"what (?:remains to be (?:established|verified|proved|confirmed|demonstrated)|do we (?:still )?need to {_ESTABLISH})"),
    ("method", rf"how {_MODAL} (?:we|you) {_ESTABLISH} (?:{_DEICTIC}|the truth of (?:it|that))"),
    ("inspection", rf"what {_MODAL} you (?:look for|have to see)"),
))
def evidence_intent(text):
    if len(text)>160 or not re.fullmatch(r"[A-Za-z ]+\?",text):
        return None
    question=" ".join(text[:-1].split())
    for label,pattern in _PATTERNS:
        if pattern.fullmatch(question):
            return label
    return None

def intent_reply(text,topic,kind):
    established=threshold_reply(text,topic,kind)
    if established is not None:return established
    # Use existing criteria and kind guard, not a new generated answer.
    criterion=threshold_reply("What would count as proof?",topic,kind)
    label=evidence_intent(text)
    return ("intent_"+label,criterion[1]) if label and criterion else None

class EvidenceIntentVisit(EvidenceThresholdVisit):
    def _select_threshold(self, raw, topic, kind):
        return intent_reply(raw,topic,kind)
