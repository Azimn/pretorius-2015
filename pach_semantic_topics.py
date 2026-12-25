"""General public topic recognition using existing authored material.

Sparse TF-IDF cosine retrieval (same family as baked lexical control), with
the native ChatScript concept vocabulary as weak expansion features.
Recognition is not entailment, permission, attribution, or response selection.
The index never learns from visitors or evaluation cases.
"""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import log, sqrt
from pathlib import Path
import re
import shlex

from pach_opinions500 import BANK, ALIASES, topic_key
from pach_grounding import safe, Hit
from pach_commons import turn_signal
from pach_habits import clauses
from pach_private_life import match as life_match, PRESS
from pach_film_opinions import normalize as life_normalize

_STOP = frozenset("""a an the i me my mine we our ours you your yours he his she her
they their them it its this that these those of to in on at by for from as is
are am was were be been being have has had do does did can could would should
will shall may might must what which how where when why who whom about regarding
think thought thoughts opinion view views feel feelings please doctor sir tell
like want wish discuss talk speak conversation subject topic there here very
rather quite much some such more most other and or but also with""".split())
_SCOPE = re.compile(r"\b(?:not|never|no|none|nobody|without|only|cannot|can't|don't|doesn't|won't|before|after|instead|unless|if)\b", re.I)
_WORD = re.compile(r"[a-z]+")
_DISCUSS = re.compile(
    r"(?:i (?:would like|want|wish) to (?:discuss|talk about|speak about)|"
    r"(?:can|could|may|shall) we (?:discuss|talk about|speak about)|"
    r"let(?: us|'s) (?:discuss|talk about|speak about)|"
    r"(?:what are your thoughts on|what is your view of|how do you feel about)) "
    r"(?P<subject>[^?!;:.]{2,140})", re.I)
_CONCEPT_PATH = Path(__file__).resolve().parent / "authored/semantic/RAWDATA/PRETORIUSREF/semantic.top"
# Exclude discourse/authority/negation concepts from topical expansion.
_NON_TOPIC = {"p_title","p_greet","p_depart","p_visit","p_interrupt","p_offer",
              "p_stay","p_ack","p_continue","p_close","p_neg"}

def _stem(word):
    # Conservative inflection normalization, not a synonym claim.
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("s") and not word.endswith(("ss","us","is")):
        return word[:-1]
    return word

def words(text):
    return tuple(_stem(w) for w in _WORD.findall(text.casefold()) if w not in _STOP)

def _concepts():
    out = {}
    for line in _CONCEPT_PATH.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"concept:\s+~(\w+)\s+\[(.*)\]\s*", line)
        if m and m[1] not in _NON_TOPIC:
            out[m[1]] = tuple(words(v) for v in shlex.split(m[2]) if words(v))
    return out

def _features(text, concepts):
    tokens = words(text)
    counts = Counter("w:"+w for w in tokens)
    for name, aliases in concepts.items():
        if any(any(tokens[i:i+len(a)] == a for i in range(len(tokens)-len(a)+1))
               for a in aliases):
            counts["c:"+name] = 0.45
    return counts

@dataclass(frozen=True)
class Topic:
    key: str
    group: str
    score: float
    shared: int
    title_score: float

class TopicIndex:
    def __init__(self):
        self.concepts = _concepts()
        docs = {}
        frequency = Counter()
        for key, card in BANK.items():
            title = _features(card.topic, self.concepts)
            speech = _features(card.speech, self.concepts)
            docs[key] = (title, speech)
            frequency.update(set(title) | set(speech))
        self.idf = {w: 1+log((1+len(docs))/(1+n)) for w,n in frequency.items()}
        self.docs = {k: (self._vector(t), self._vector(s), set(t))
                     for k,(t,s) in docs.items()}

    def _vector(self, counts):
        values = {w: min(n, 3)*self.idf[w] for w,n in counts.items() if w in self.idf}
        norm = sqrt(sum(v*v for v in values.values()))
        return {w:v/norm for w,v in values.items()} if norm else {}

    def rank(self, text, limit=5):
        if not text or len(text)>350:
            return ()
        features = _features(text, self.concepts)
        query = self._vector(features)
        result = []
        for key,(title,speech,title_terms) in self.docs.items():
            title_score = sum(v*title.get(w,0) for w,v in query.items())
            speech_score = sum(v*speech.get(w,0) for w,v in query.items())
            # Topic labels are stronger evidence than words in an answer.
            score = max(title_score, 0.65*speech_score + 0.35*title_score)
            shared = sum(w.startswith("w:") for w in set(features)&title_terms)
            if score >= 0.12:
                result.append(Topic(key, BANK[key].group, score, shared, title_score))
        return tuple(sorted(result, key=lambda t:(-t.score,t.key))[:limit])

@lru_cache(maxsize=1)
def index():
    return TopicIndex()

def subject(raw):
    m = _DISCUSS.fullmatch(raw.strip().casefold().replace("’","'").rstrip("?.!"))
    return m["subject"] if m else None

def public(raw):
    if not safe(raw) or turn_signal(raw) in {"release","depart","clarify"}:
        return False
    if len(clauses(raw)) != 1:
        return False
    body = life_normalize(raw)
    return not life_match(body) and not PRESS.match(body)

def recognize(raw):
    """Return ranked topic hypotheses, not a claim about the speaker's belief."""
    if not public(raw):
        return ()
    return index().rank(subject(raw) or raw)

def discussion(raw, recent):
    """Only explicit public discussion requests may activate this fallback.

    Exact labels and existing conjunction aliases are accepted. A fuzzy
    match must cover the lexical title and query with at least two shared
    content words, retain scope markers, and beat the runner-up. Broad
    concept-only matches remain hypotheses and do not authorize an answer.
    """
    if not public(raw):
        return ()
    s = subject(raw)
    if not s:
        return ()
    key = topic_key(s)
    if key not in BANK:
        aliases = {k for k,patterns in ALIASES if all(p.search(s) for p in patterns)}
        if len(aliases) == 1:
            key = next(iter(aliases))
        elif len(aliases)>1:
            return ()
        else:
            ranked = index().rank(s)
            if not ranked:
                return ()
            best = ranked[0]
            title = BANK[best.key].topic
            q,t = set(words(s)),set(words(title))
            if (best.shared < 2 or best.title_score < .70
                    or len(q&t)/max(1,len(q)) < .80
                    or len(q&t)/max(1,len(t)) < .80
                    or (len(ranked)>1 and best.score-ranked[1].score < .09)):
                return ()
            key = best.key
        if set(_SCOPE.findall(s)) != set(_SCOPE.findall(BANK[key].topic.casefold())):
            return ()
    card = BANK[key]
    if any(card.speech in line for line in recent):
        return ()
    return (Hit("semantic_discussion", card.speech, card=key, act="question"),)
