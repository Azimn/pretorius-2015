"""Opt-in ordinary explicit return phrasing over unchanged bounded receipts.

No fuzzy topic guessing, new evidence, or third suspended topic. The exact
original topic parser and custody checks still decide whether a return is
possible. No quoted, compound, negated, or underspecified request accepted.
"""
import re
from pach_testimony_reentry import return_topic
from pach_two_suspensions import TwoSuspensionsVisit
from pach_opinions500 import topic_key,BANK

RETURN_PHRASING="hybrid-integrated-return-phrasing-offline"
# Complete standalone requests with a specifically named inquiry.
_CLAUSE=r"(?:what the witnesses said about|the testimony about|the accounts concerning)"
_RETURN_QUESTION=re.compile(r"(?:can we|could we|may we) (?:go back to|return to|revisit) "+_CLAUSE+r" ([a-z ]+)\?",re.I)
_RETURN_DECLARATION=re.compile(r"(?:i['’]d like to|i would like to|let us|let['’]s) (?:go back to|return to|revisit) "+_CLAUSE+r" ([a-z ]+)\.",re.I)

def ordinary_return_topic(raw):
    inherited=return_topic(raw)
    if inherited is not None:return inherited
    if len(raw)>160:return None
    m=_RETURN_QUESTION.fullmatch(raw) or _RETURN_DECLARATION.fullmatch(raw)
    if not m:return None
    k=topic_key(m[1])
    return k if k in BANK else None

class ReturnPhrasingVisit(TwoSuspensionsVisit):
    def _return_topic(self,raw):
        return ordinary_return_topic(raw)
