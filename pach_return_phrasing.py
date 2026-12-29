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

    def turn(self,text):
        raw=text.strip()
        topic=ordinary_return_topic(raw)
        prior=self._question_binding()
        self._explicit_return=None
        # Only pre-empt a competing semantic opinion if the exact inquiry
        # is already eligible for return. Do not suppress a normal opinion
        # when the visitor's claimed prior conversation cannot be verified.
        if topic is not None and return_topic(raw) is None:
            s=self._suspended_testimony
            e=self._earlier
            latest=(s and s[1][2]==topic and self._valid_suspension(s)
                    and prior[1]-s[0][1]<=8
                    and prior==(s[5][-1] if s[5] else s[0]))
            earlier=(e and e[2] and e[0][1][2]==topic and self._valid_span(e)
                     and e[1] and prior==e[1][-1])
            if latest or earlier:self._explicit_return=topic
        try:
            return super().turn(text)
        finally:
            self._explicit_return=None

    def _lookup_part(self,part,parts):
        match=super()._lookup_part(part,parts)
        if (match and match[1]=='semantic' and len(parts)==1
                and getattr(self,'_explicit_return',None) is not None):
            return None
        return match
