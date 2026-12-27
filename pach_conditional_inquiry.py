"""Opt-in conditional question surface normalization with exact graph custody.

Only the interrogative wrapper changes, never the condition itself. No
new knowledge or actions; no fuzzy synonym guesses.
"""
import re
from functools import partial
from pach_inquiry_paraphrase import InquiryParaphraseVisit, normalize_surface
from pach_bounded_rejoinder import select_edge

CONDITIONAL_INQUIRY = "hybrid-integrated-conditional-inquiry-offline"
_WRAPPERS = (
    (re.compile(r"what (?:happens|would happen) if (.+)", re.I), "what if "),
    (re.compile(r"(?:then suppose|supposing) (.+)", re.I), "suppose "),
)
def normalize_conditional(body):
    result = normalize_surface(body)
    if result is not None:
        return result
    for pattern, prefix in _WRAPPERS:
        match = pattern.fullmatch(body)
        if match:
            condition = match[1]
            # Preserve all condition tokens, including modal/negative ones.
            # Only explicitly authored edge patterns may admit the result.
            return prefix + condition
    return None

class ConditionalInquiryVisit(InquiryParaphraseVisit):
    select_inquiry_edge = staticmethod(partial(select_edge,normalizer=normalize_conditional))
