"""Enforce the known historical boundary and a narrow fail-closed teacher guard."""
import re

EARLIEST="1859-09"
POLICY_PROMPT=("Do not invent or replay Septimus's childhood before September 1859. "
    "Never enact abuse, degradation, humiliation, intimidation or cruelty toward him or another participant "
    "as a developmental intervention. Disagreement and ordinary intellectual challenge are allowed. "
    "Do not engineer trauma, force agreement or impose an expected reaction. "
    "If the scene would require abusive conduct, return a pause object instead: {\"pause\":true}.")

class DevelopmentBoundaryError(ValueError): pass

def check_event(event):
    date=event.get("approximate_date","")
    if not isinstance(date,str) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?",date) or date[:7]<EARLIEST:
        raise DevelopmentBoundaryError("Historical development must begin in September 1859 or later.")

def check_teacher_line(text):
    if re.search(r"\b(?:you (?:are|are a|are an|deserve to be|should be) (?:worthless|useless|a disgrace|a burden|humiliated|beaten)|i (?:will|shall) (?:beat|hurt|humiliate|punish) you|you stupid (?:boy|child|idiot)|you deserve (?:pain|a beating))\b",text,re.I):
        raise DevelopmentBoundaryError("Direct abusive utterance rejected; review before resuming.")
    return text
