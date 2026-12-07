"""Bounded, data-driven proposition assessment for a conversational subject.

This is not a general syntactic parser. A caller supplies the active case,
lexical grounding, admissible hypotheses, and established observations. The
visitor's language can propose or challenge a hypothesis; it never changes
the supplied observations. Case dictionaries and yielded results are separate
from dialogue generation.

Case: {"entities": {concept: [aliases, ...]}, "hypotheses": [{
    "id": str, "relation": str, "participants": [canonical_ids, ...],
    "cues": [[concept, ...], ...],  # any group, all concepts in that group
    "diagnostics": {observation_id: signed_nonzero_weight}
}], "observations": {observation_id: True | False | None}}.

Positive diagnostic weights predict an observation, negative weights predict
its absence. False is an observed absence; None/missing is unknown. Mixed
evidence is reported as such even if the weighted balance favors one side.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Proposition:
    relation: str
    participants: tuple[str, ...]
    polarity: bool                      # affirms the named relation
    modality: str                       # asserted, tentative, or question


@dataclass(frozen=True)
class Assessment:
    proposition: Proposition
    hypothesis: str
    judgment: str                       # supported, contradicted, mixed, unresolved
    supports: tuple[str, ...]
    contradicts: tuple[str, ...]
    balance: float
    clause: str                         # normalized source fragment for diagnostics


_CONTRACTIONS = {
    "isn't": "is not", "aren't": "are not", "wasn't": "was not", "weren't": "were not",
    "can't": "can not", "couldn't": "could not", "won't": "will not", "wouldn't": "would not",
    "doesn't": "does not", "don't": "do not", "didn't": "did not", "hasn't": "has not",
    "haven't": "have not", "hadn't": "had not", "mustn't": "must not",
    "there's": "there is", "it's": "it is", "that's": "that is",
    "i'm": "i am", "i've": "i have", "you've": "you have",
}
_CONTRACTION = re.compile(r"\b(?:" + "|".join(map(re.escape, _CONTRACTIONS)) + r")\b")
_WORDS = re.compile(r"[a-z0-9]+")
_CLAUSES = re.compile(r"[.!?;]+|\b(?:or|but|whereas)\b|,\s*(?=(?:perhaps|maybe|instead)\b)")
_SCOPED_CLAUSES = re.compile(_CLAUSES.pattern + r"|,\s*(?:while|although|and)\s+")
_TENTATIVE = re.compile(r"\b(?:perhaps|maybe|possibly|probably|suppose|supposing|say|imagine|"
                        r"suspect|think|wonder|reckon|seems?|looks? like|plausible|likely|"
                        r"might|may|could|would|must)\b")
_QUESTION = re.compile(r"^(?:can|could|is|are|was|were|would|did|do|has|have|might|"
                       r"what if|how|why|which|who)\b")
_PREDICATE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|had|has|have|make|made|makes|"
    r"explain\w*|caus\w*|lead\w*|led|break|broke|crack\w*|split\w*|fail\w*|"
    r"leave|left|mistook|mistak\w*|substitut\w*|replac\w*|played|playing|"
    r"passed|pass|went|go|heated|gets?|got|lacked|lacks|lack|acted|worked|"
    r"bent|moved|leaked|leaks|stood|appeared|turn(?:s|ed)?|found|"
    r"gave|give|show(?:ed|s)?|seem\w*|look\w*|held|fell|fall|came)\b"
)
_NON_CLAIM = re.compile(
    r"^(?:i\s+)?(?:read|wrote|saw|heard|bought|found|brought)\s+"
    r"(?:a|an|the|that|some)\b.*\b(?:book|story|note|poem|play|film|letter|article)\b"
)
_OUTER_NEGATION = re.compile(
    r"\b(?:not|never)\s+(?:think|believe|suppose|seem|suspect|imagine)\b|"
    r"\bno (?:evidence|reason|chance|sign)\b|"
    r"\b(?:could not have|can not (?:be|have)|impossible (?:that|for|to))\b"
)
_NEGATION = re.compile(r"\b(?:no|not|never|neither)\b(?!\s+(?:only|just|merely)\b)")
_UNCERTAIN_NEGATION = re.compile(
    r"\bnot (?:necessarily|certain(?:ly)?|sure(?:ly)?)\b|"
    r"\b(?:can not|could not) (?:tell|say|know|decide)(?: for certain)?\b|"
    r"\b(?:do not know|am not sure) whether\b"
)
_QUOTED_REPORT = re.compile(
    r"\b(?:said|wrote|claimed|quoted|suggested)\s*[:;,]?\s*[\u0022\u201c\u2018\u0027]"
)
_ABSENCE = re.compile(r"\b(?:absent|absence|empty|bare|vacant|unfilled|missing|without|"
                      r"lack(?:s|ed|ing)?|nothing)\b")
_PRESENCE = re.compile(
    r"\b(?:there (?:is|was|were|must be)|did have|had|contains?|held|intact|present|"
    r"was real|is real|reflected)\b"
)


def _surface(value: str) -> str:
    value = value.casefold().replace("’", "'").replace("‘", "'")
    return _CONTRACTION.sub(lambda m: _CONTRACTIONS[m[0]], value)


def _words(value: str) -> str:
    return " ".join(_WORDS.findall(_surface(value)))


def _mentions(normalized: str, entities: dict) -> set[str]:
    text = f" {normalized} "
    return {
        concept for concept, aliases in entities.items()
        if any(key and f" {key} " in text
               for alias in (concept.replace("_", " "), *aliases)
               if (key := _words(alias)))
    }


def _polarity(relation: str, normalized: str, modality: str) -> bool | None:
    normalized = _UNCERTAIN_NEGATION.sub(" ", normalized)
    outer = _OUTER_NEGATION.search(normalized)
    # "not think" denies the inferential act; an embedded absence marker
    # is still part of the proposition being denied.
    local = _OUTER_NEGATION.sub(" ", normalized) if outer else normalized
    negatives = len(_NEGATION.findall(local))
    if relation != "absent":
        return not (bool(outer) ^ bool(negatives % 2))
    absent_marks = negatives + bool(_ABSENCE.search(local))
    if absent_marks:
        # 'No ... missing' or 'not ... without' reverses the absence.
        if negatives and _ABSENCE.search(local) and re.search(
            r"\b(?:not|never)\s+(?:(?:really|actually|entirely)\s+)?"
            r"(?:absent|empty|bare|missing|without)\b", local
        ):
            in_scope = False
        else:
            in_scope = True
        return bool(in_scope) ^ bool(outer)
    if _PRESENCE.search(local) and modality != "question":
        return bool(outer)
    # A bare question whether a component is present must not be reported
    # as a positive absence theory.
    return None


def _judge(hypothesis: dict, observations: dict, proposition: Proposition,
           clause: str) -> Assessment:
    supports = []
    contradicts = []
    balance = 0.0
    for key, weight in hypothesis.get("diagnostics", {}).items():
        observation = observations.get(key)
        if not isinstance(observation, bool) or not weight:
            continue
        signed = float(weight) * (1 if observation else -1)
        if not proposition.polarity:
            signed *= -1
        balance += signed
        (supports if signed > 0 else contradicts).append(key)
    judgment = ("mixed" if supports and contradicts else "supported" if supports else
                "contradicted" if contradicts else "unresolved")
    return Assessment(proposition, hypothesis["id"], judgment, tuple(supports),
                      tuple(contradicts), balance, clause)


def assess(text: str, case: dict, *, scoped: bool = False) -> tuple[Assessment, ...]:
    """Parse bounded clauses/alternatives, then compare to case observations.

    Plain mentions, unknown terms, and explicitly non-claim framing do not
    manufacture a proposition. Unknown observation IDs do not confer support.
    The caller decides which case was actually disclosed and whether to speak.
    """
    if not isinstance(text, str) or len(text) > 2048:
        return ()
    if _QUOTED_REPORT.search(text.casefold()):
        return ()
    surface = _surface(text)
    clauses = []
    last = 0
    for match in (_SCOPED_CLAUSES if scoped else _CLAUSES).finditer(surface):
        clauses.append((surface[last:match.start()], "?" in match[0], match[0].strip()))
        last = match.end()
    clauses.append((surface[last:], False, ""))
    results = []
    seen = set()
    inherit = None
    inherit_negation = False
    entities = case.get("entities", {})
    for chunk, question, separator in clauses[:16]:
        normalized = _words(re.sub(r"^\s*(?:no|yes|well|right),\s*", "", chunk))
        # A conversational repair or a comparison is not a direct assertion
        # of its referenced alternative. Leave unsupported scope unresolved.
        disavowal = re.search(r"\b(?:not|never) (?:saying|claiming|asserting|suggesting|arguing)\b", normalized)
        comparison = re.search(r"\b(?:more|less|rather|likelier|better|worse)\b.*\bthan\b|\btoo elaborate\b", normalized)
        if not normalized or _NON_CLAIM.search(normalized) or disavowal or comparison:
            inherit = None
            inherit_negation = False
            continue
        tentative = bool(_TENTATIVE.search(normalized) or _UNCERTAIN_NEGATION.search(normalized))
        modality = ("question" if question or _QUESTION.search(normalized) else
                    "tentative" if tentative else inherit or "asserted")
        previous = inherit
        previous_negation = inherit_negation
        inherit = modality if separator in {"or", "but"} else None
        inherit_negation = separator == "or" and bool(_NEGATION.search(normalized))
        terms = _mentions(normalized, entities)
        predicate = bool(_PREDICATE.search(normalized))
        elliptical_question = question and any(
            normalized in {_words(alias), f"a {_words(alias)}", f"an {_words(alias)}",
                           f"the {_words(alias)}"}
            for concept in terms for alias in (concept.replace("_", " "), *entities[concept])
        )
        explicit_fragment = bool(re.match(r"^(?:no|not|without)\b", normalized)) or bool(
            question and _ABSENCE.search(normalized)
        )
        if not (tentative or predicate or previous or elliptical_question or explicit_fragment):
            continue
        if previous_negation and not (predicate or tentative or explicit_fragment):
            normalized = f"not {normalized}"
        for hypothesis in case.get("hypotheses", ()):
            participants = tuple(hypothesis["participants"])
            groups = hypothesis.get("cues", (participants,))
            if not any(group and terms.issuperset(group) for group in groups):
                continue
            polarity = _polarity(hypothesis["relation"], normalized, modality)
            key = (hypothesis["id"], polarity)
            if polarity is None or key in seen:
                continue
            seen.add(key)
            proposition = Proposition(hypothesis["relation"], participants, polarity, modality)
            results.append(_judge(hypothesis, case.get("observations", {}),
                                  proposition, normalized))
    return tuple(results)
