"""Opt-in inquiry surface normalization after a delivered dialogue binding.

Only one discourse marker is removed. Negation, content, modality and
referents are retained. No fuzzy matching or guessed synonym substitution.
"""
import re
from functools import partial
from pach_art_print_inquiry import ArtPrintInquiryVisit
from pach_bounded_rejoinder import select_edge

INQUIRY_PARAPHRASE = "hybrid-integrated-inquiry-paraphrase-offline"
# One surface variation, never a chain of rewrites.
_FRONT = re.compile(r"then ((?:would|could|can|does|do|is|what|which|how)\b.+)",re.I)
_TAIL = re.compile(r"((?:would|could|can|does|do|is|what|which|how)\b.+) then",re.I)
_PERSONAL = re.compile(r"((?:(?:what|which|how) )?(?:would|could) you) personally (.+)",re.I)

def normalize_surface(body):
    alternatives=[]
    for pattern in (_FRONT,_TAIL):
        if match:=pattern.fullmatch(body):
            alternatives.append(match[1])
    if match:=_PERSONAL.fullmatch(body):
        alternatives.append(match[1]+" "+match[2])
    if len(alternatives)!=1:
        return None
    result=alternatives[0]
    if any(pattern.fullmatch(result) for pattern in (_FRONT,_TAIL,_PERSONAL)):
        return None
    return result

class InquiryParaphraseVisit(ArtPrintInquiryVisit):
    select_inquiry_edge = staticmethod(partial(select_edge,normalizer=normalize_surface))
