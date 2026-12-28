"""Compositional question recognition, scoped by the delivered detail witness.

The lexical slots are intentionally closed classes; no fuzzy matching, external
facts or global question router. The existing runtime owns expiry and actor binding.
"""
import re
from pach_detail_judgment import DetailJudgmentVisit, detail_judgment
from pach_motive_reciprocal import single_question

SEMANTIC_JUDGMENT = "hybrid-integrated-semantic-judgment-offline"
_REF = r"(?:this|that|the evidence|the proof)"
_QUANTITY = r"(?:enough|sufficient|adequate)"
_PROOF = r"(?:evidence|proof|information)"
_MORE = r"(?:more|further|other|additional)"
_NEED = r"(?:need|require|want)"
# Each grammar consumes the full question. In particular the evaluator is
# explicitly 'you', and no additional object/actor can be attached.
_GRAMMAR = (
    ("insufficient", rf"(?:does|would|could) {_REF} (?:convince|satisfy) you"),
    ("insufficient", rf"(?:is|was) {_REF} (?:conclusive|{_QUANTITY}(?: {_PROOF})?)"),
    ("insufficient", rf"(?:would|could) {_REF} count as {_QUANTITY} {_PROOF}"),
    ("further_evidence", rf"what {_MORE}(?: {_PROOF})? (?:do|would|could) you {_NEED}"),
    ("further_evidence", rf"what (?:is|remains) (?:still )?(?:missing|unproven|uncertain)"),
    ("further_evidence", rf"what (?:do|would|could) you (?:still )?{_NEED} to (?:know|establish|verify)"),
)
_PATTERNS = tuple((kind,re.compile(expr,re.I)) for kind,expr in _GRAMMAR)
_CANONICAL = {"insufficient":"Does that settle the matter?",
              "further_evidence":"What remains to be established?"}

def question_intent(raw):
    if not isinstance(raw,str) or len(raw)>180 or not single_question(raw):
        return None
    body = " ".join(raw[:-1].split())
    matches = {kind for kind,pattern in _PATTERNS if pattern.fullmatch(body)}
    return next(iter(matches)) if len(matches)==1 else None

def semantic_judgment(raw,topic,source,detail):
    old=detail_judgment(raw,topic,source,detail)
    if old is not None:
        return old
    intent=question_intent(raw)
    if intent is None:
        return None
    # Reuse existing source/detail validation and topical original wording.
    return detail_judgment(_CANONICAL[intent],topic,source,detail)

class SemanticJudgmentVisit(DetailJudgmentVisit):
    select_judgment=staticmethod(semantic_judgment)
