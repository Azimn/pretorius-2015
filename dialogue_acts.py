"""Closed-class English conversational acts; no character data or visit state.

Finish recognition on the whole clause. Never use a near-match as evidence
for a new fact, person, polarity, or relationship. Adapters choose which acts
an actually delivered utterance licenses and what to say in response.
"""
import re
from pach_commons import surface

# Discourse particles can vary independently of the clause. Negation,
# modifiers of the proposition, and named entities are not discarded.
_PREFIX = re.compile(r"^(?:(?:well|ah|oh|frankly|honestly|actually),?\s+){1,2}")
_SUFFIX = re.compile(r",?\s+please$")
_EXPAND = re.compile(r"\b(i'm|can't|don't|haven't|hasn't|that's|let's)\b")
_EXPANSIONS = {"i'm": "i am", "can't": "cannot", "don't": "do not",
               "haven't": "have not", "hasn't": "has not", "that's": "that is", "let's": "let us"}

_MOD = r"(?:really |quite |quite yet |entirely |particularly |fully |exactly |completely )?"
_CUE = r"(?:that|it|your (?:point|argument|explanation|reasoning|view))"

# Compositional, character-independent families. There are deliberately no
# open semantic slots in these patterns. A fresh proposition gets no act.
_FAMILIES = {
    "continue": (True, r"(?:could|would|can|will) you (?:please )?(?:continue|go on|carry on|elaborate|explain)(?: a (?:little|bit)(?: longer| further)?)?"
                 r"|(?:could|would|can|will) you (?:please )?(?:(?:expand|elaborate) on (?:that|it|your point)|go into (?:a little |a bit |more )?(?:more )?detail)"
                 r"|(?:please )?(?:go on|carry on|continue)(?: a (?:little|bit)(?: longer)?)?"
                 r"|(?:(?:could|would|can|will) you )?(?:please )?(?:tell me|say) (?:a little |a bit |something )?more(?: about (?:it|that))?"),
    "reason": (True, r"(?:why(?: exactly)?|why (?:do you (?:think|say) (?:that|so)|is that)|how (?:did|do) you (?:come to|arrive at|reach) (?:that|such a|your) (?:conclusion|view|position|opinion)"
                r"|what (?:is your (?:reason|reasoning)|makes you (?:think|say) (?:that|so)|led you to (?:think that|that (?:view|conclusion))))"),
    "disagree": (False, r"(?:i (?:still )?(?:am not " + _MOD + r"(?:persuaded|convinced)|(?:am|remain) " + _MOD + r"unconvinced)"
                  r"|i (?:still )?(?:do not|cannot) " + _MOD + r"(?:agree(?: with " + _CUE + r")?|(?:buy|accept) " + _CUE + r")"
                  r"|(?:you|that|it|your (?:point|argument|explanation)) (?:have not|has not) " + _MOD + r"(?:convinced|persuaded) me(?: yet)?"
                  r"|i do not find " + _CUE + r" (?:convincing|persuasive)|i still disagree(?: with " + _CUE + r")?)"),
    "not_understood": (False, r"i (?:(?:still )?(?:do not|cannot|have not) " + _MOD + r"(?:follow(?:ed)?|understand|grasp(?:ed)?) " + _CUE
                       + r"|(?:am still|still am) not (?:following|understanding) (?:that|it|you))"),
    "understood": (False, r"(?:now )?(?:i (?:see|understand|get) (?:that|it|your point|what you mean)(?: now)?"
                   r"|that (?:makes sense|is clear)(?: to me)? now)"),
    "evidence": (True, r"(?:what (?:would|might|could) (?:convince|persuade|satisfy) you(?: otherwise)?"
                  r"|what (?:would|might) (?:settle (?:it|that)(?: for you)?|change your (?:mind|view)|you (?:count|take|accept) as (?:proof|evidence))"
                  r"|what (?:would count|counts) as (?:proof|evidence))"),
    "admit_difficulty": (True, r"(?:was (?:it|that) (?:hard|difficult) (?:for you )?to admit(?: that)?|was admitting (?:that|it) (?:hard|difficult)(?: for you)?)"),
    "acknowledge_candor": (False, r"(?:i (?:do )?appreciate your (?:honesty|candou?r|frankness)|thank you for being (?:honest|candid|frank))"),
    "ambiguous_reference": (True, r"(?:which (?:one|thing|part) (?:do you mean|are you (?:referring|pointing) to)|what (?:are you referring to|do you mean by (?:it|that)))"),
    "pause": (True, r"(?:please )?(?:(?:can|could|may) we (?:pause|stop)(?: for)? (?:a moment|a minute|a second)|(?:pause|hold on|wait) (?:a moment|a minute|a second))"),
}
PATTERNS = {key: (allow_question, re.compile(value)) for key, (allow_question, value) in _FAMILIES.items()}


def form(text):
    """Normalize contractions and politeness while preserving clause content."""
    text = _PREFIX.sub("", surface(text))
    return _EXPAND.sub(lambda m: _EXPANSIONS[m[0]], text)


def detect(text):
    """Return one closed conversational act or abstain. Scope is the caller's job."""
    normalized = _SUFFIX.sub("", form(text))
    if not normalized or len(normalized) > 120 or re.search(r"[.!?;:\"“”]", normalized):
        return None
    hits = [key for key, (may_ask, pattern) in PATTERNS.items()
            if (may_ask or not text.rstrip().endswith("?")) and pattern.fullmatch(normalized)]
    return hits[0] if len(hits) == 1 else None


_NAMED = re.compile(
    r"(?:(?P<correction>(?:no,? )?i (?:meant|was (?:talking about|referring to)|had in mind))|"
    r"(?P<switch>(?:(?:could|can|may) we|let us|i would rather|i'd rather) (?:(?:talk|speak) about|discuss)|"
    r"what do you think (?:of|about)|what is your opinion (?:of|on))|"
    r"(?P<return>(?:(?:could|can|may) we |let us )?(?:return|go back) to|back to)) "
    r"(?P<target>[^?:.!;\",]{1,100}?)(?: instead)?")


def named_move(text, resolve):
    """Use character-supplied exact subject resolver; never rank names."""
    match = _NAMED.fullmatch(form(text))
    if match:
        target = resolve(match['target'])
        if target is not None:
            return ("correction" if match["correction"] else "return" if match["return"] else "switch", target)
    return None


def licensed_edges(edges, act, licenses):
    """Select a unique edge exactly when the adapter licenses the act."""
    hits = [edge for pattern, edge in edges if act in licenses(pattern, edge)]
    return hits[0] if len(hits) == 1 else None
