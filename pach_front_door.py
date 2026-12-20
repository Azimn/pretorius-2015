"""Research-only retrieval followed by closed proposition authorization.

The shortlist cannot authorize speech. Each public card has a typed question
family and admissible argument values. Unconsumed words, reversed roles,
embedded claims and negation outside the licensed family all fail closed.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from pach_commons import surface
from pach_grounding import safe
from pach_habits import clauses
from pach_opinions500 import BANK
from pach_public_thread import PUBLIC, Thread, Proposal, released
from pach_conversation_graphs import GRAPHS, ACCESS_POINTS

# Shared question families. Subjects are bounded authored slots, not wildcards.
FAMILIES = {
    "preference": (
        r"(?:do you|would you) (?:really |still |rather )?(?:like|enjoy|prefer|care for|take pleasure in) (?:the |a |some )?{subject}",
        r"(?:do you|would you) get (?:much |any |some )?pleasure (?:from|out of) {subject}",
        r"(?:how do you feel about|what is your opinion of) {subject}",
    ),
    "endurance": (
        r"(?:could|would|can) you (?:sit through|listen to|bear) (?:a |the )?(?:whole|full|entire) evening of {subject}",
        r"(?:could|would|can) you (?:listen to|bear) {subject} (?:all evening|all night)",
    ),
    "choice": (
        r"(?:are you (?:a man|one) for|do you prefer|would you choose) {subject} or (?:for )?{alternative}",
        r"(?:which do you prefer|which would you choose),? {subject} or {alternative}",
    ),
    "former_pupil": (
        r"(?:was|has) {subject} (?:ever )?(?:been )?(?:one of your (?:pupils|students)|your (?:pupil|student)|one of yours)(?:,? (?:back )?when you (?:still )?taught)?",
        r"did you (?:ever )?teach {subject}",
    ),
    "technical_comparison": (
        r"which of you (?:got the scale right|achieved (?:normal|full) size|succeeded at full size),? (?:you or {subject}|{subject} or you)",
        r"(?:who|which of you) (?:reached|achieved|obtained) (?:normal|full) size,? (?:you or {subject}|{subject} or you)",
    ),
    "fiction_standard": (
        r"(?:do|would) you hold it against (?:a|the) {subject} if (?:the|his|her|their) science (?:is|was) (?:all )?wrong",
        r"(?:do|would) you object to (?:a|the) {subject} (?:getting|making) the science wrong",
    ),
    "literary_judgment": (
        r"(?:is|was) {subject} better when (?:he|the author) (?:stops|stopped) telling (?:you|us|the reader) whom to (?:despise|dislike|condemn)",
        r"(?:do|would) you prefer {subject} without (?:the |his )?moral (?:lessons|judgments|arrangements)",
    ),
    "repetition": (
        r"what bothers you (?:sooner|more),? {subject} or {alternative}",
        r"(?:do|would) you (?:still )?like {subject} (?:after|once) (?:it has been|they have) (?:played|repeated) (?:several times|again and again)",
    ),
    "teaching_interest": (
        r"were (?:any|some) of your {subject} (?:sharp|clever|intelligent) enough to be (?:a nuisance|troublesome)",
        r"do you (?:like|enjoy) {subject} who (?:challenge|correct|contradict) you",
    ),
    "beautiful_result": (
        r"have you ever (?:kept|retained) {subject} because it (?:looked|seemed) (?:too )?(?:handsome|beautiful|elegant) (?:to throw away|to discard)",
        r"have you ever been (?:misled|deceived) by {subject}",
    ),
}
@dataclass(frozen=True)
class Card:
    key: str
    kind: str
    speech: str
    family: str
    cues: frozenset
    rules: tuple

def words(s):
    return frozenset(re.findall(r"[a-z]+", s.casefold())) - {"the", "a", "an", "of", "to", "in", "and", "or", "it", "you", "your", "he", "she", "is", "was", "for", "over", "with"}

def alternatives(values):
    return "(?:" + "|".join(re.escape(s) for s in values) + ")"

def load():
    rows=json.loads((Path(__file__).parent/"authored/front_door.json").read_text())
    cards=[]
    film={r["id"]:r for r in json.loads((Path(__file__).parent/"authored/film_opinions.json").read_text())}
    for row in rows:
        key,kind=row["key"],row["kind"]
        if kind=="story":
            speech=PUBLIC[key].opening[row["index"]]
            if row.get("last_sentence"):
                speech=speech.rsplit(". ",1)[-1]
        elif kind=="opinion":
            speech=BANK[key].speech
        elif kind=="graph":
            assert not GRAPHS[key]["gate"]
            speech=ACCESS_POINTS[key]["introduction"] if row.get("intro") else GRAPHS[key]["opening"]
        elif kind=="film":
            speech=film[key]["openings"][row["index"]]
        else:
            raise ValueError(kind)
        slots={k:alternatives(v) for k,v in row["slots"].items()}
        rules=tuple(re.compile(p.format(**slots)) for p in FAMILIES[row["family"]])
        cues=words(" ".join(s for values in row["slots"].values() for s in values))
        cards.append(Card(key,kind,speech,row["family"],cues,rules))
    return tuple(cards)

CARDS=load()

def shortlist(raw, cards=CARDS, limit=5):
    # Lexical overlap is a candidate generator, not a belief score.
    query=words(raw)
    scored=[(len(query & card.cues)/max(1,len(card.cues)), card) for card in cards]
    return tuple(card for score,card in sorted(scored,key=lambda x:(-x[0],x[1].key,x[1].family))[:limit] if score)

def authorize(raw, blocked=frozenset(), withheld=frozenset(), recent=frozenset()):
    if not safe(raw) or len(clauses(raw))!=1 or released(raw) or not raw.rstrip().endswith("?"):
        return None, ()
    body=surface(raw)
    candidates=shortlist(body)
    passed=[]
    for card in candidates:
        key=card.key
        if key in blocked or card.speech in recent:
            continue
        if card.kind=="graph" and (key in withheld or GRAPHS[key]["topic"] in blocked):
            continue
        if card.kind=="film" and ({"henry","pupils","teacher_rival"} & set(blocked) or "teacher_rival" in withheld):
            continue
        if any(rule.fullmatch(body) for rule in card.rules):
            passed.append(card)
    return (passed[0] if len(passed)==1 else None), tuple(c.key for c in candidates)

def proposal(card):
    if card.kind=="opinion":
        thread=Thread("opinion",card.key,frozenset({"opening"}),card.speech)
    elif card.kind=="story":
        thread=Thread("story",card.key,frozenset({card.speech}),card.speech)
    else:
        return None
    return Proposal(thread,card.speech,"opening",card.key)
