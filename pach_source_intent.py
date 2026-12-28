"""Compositional source-status inquiry, bound to the existing delivered assessment."""
import re
from pach_evidence_intent import EvidenceIntentVisit
from pach_source_status import source_reply

SOURCE_INTENT="hybrid-integrated-source-intent-offline"
_REF=r"(?:it|that|this|the (?:claim|finding|result|matter|report|account))"
_PATTERNS=tuple((label,re.compile(pattern,re.I)) for label,pattern in (
 ("observation",rf"(?:did|have) you (?:see|seen|witness|witnessed|examine|examined|observe|observed) {_REF} (?:yourself|personally|with your own eyes)"),
 ("observation",r"(?:was|is) (?:that|this|it) your own (?:observation|finding)"),
 ("established",rf"(?:is|was|has) {_REF} (?:actually |really )?(?:been )?(?:established|verified|proven|proved|confirmed|demonstrated)"),
 ("established",r"do (?:we|you) know (?:that|this|it) for (?:certain|sure)"),
 ("testimony",r"are you taking my word for (?:it|that|this)"),
 ("testimony",rf"(?:is|was) {_REF} based on my (?:report|account|testimony|statement)"),
 ("testimony",r"are you (?:relying|depending) on (?:my (?:report|account|testimony|statement)|what I told you)"),
 ("testimony",rf"does {_REF} (?:rest|depend) on my (?:report|account|testimony|statement)"),
))
_CANON={"observation":"Did you see that yourself?","established":"Is that actually established?","testimony":"Are you relying on my account?"}

def source_intent(text):
    if len(text)>160 or not re.fullmatch(r"[A-Za-z ]+\?",text):
        return None
    q=" ".join(text[:-1].split())
    return next((label for label,pattern in _PATTERNS if pattern.fullmatch(q)),None)

def source_intent_reply(raw,kind):
    existing=source_reply(raw,kind)
    if existing is not None:return existing
    label=source_intent(raw)
    if label is None:return None
    return source_reply(_CANON[label],kind)

class SourceIntentVisit(EvidenceIntentVisit):
    def _select_source(self,raw,kind):
        return source_intent_reply(raw,kind)
