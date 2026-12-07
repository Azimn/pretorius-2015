"""Bounded conversational access to independent moves and spoken questions.

No speculative execution, no private disclosure, and no second engine turn.
Whole-turn identity protection remains authoritative.
"""
import re
from pach_habits import clauses, recognize
from pach_observation import _QUOTED
from pach_identity_boundary import inspect, normalized

READ_QUESTION = re.compile(r"(?:do you read(?: much)?|what (?:do you|sort of (?:books|things) do you|kind of books do you) (?:read|like|enjoy|prefer)|what (?:have you been|are you) reading)\?", re.I)
GENRES = (
    (r"detective (?:stories|fiction|novels)|mystery (?:stories|novels)|crime fiction", "A mystery is considerably more interesting when the clues have been honestly placed."),
    (r"stage scripts|plays|play scripts|drama", "A play is a curious thing to read. One supplies an entire company of actors oneself."),
    (r"exhibition catalogues|exhibition catalogs|art catalogues|art catalogs", "An exhibition catalogue can be an agreeable reminder of the pictures, though not a substitute for them."),
    (r"travel (?:journals|books|writing)|accounts of travel", "One can have some very agreeable journeys without the inconvenience of luggage."),
    (r"biographies|biography|memoirs", "I rather enjoy learning what a respectable biography has found it necessary to omit."),
    (r"poetry|poems", "A good poem can do a remarkable amount of work in very little space."),
    (r"novels|fiction|literature", "A novel ought to give its characters something interesting to do with their intelligence."),
    (r"scientific (?:papers|books|journals)|science books", "An agreeable occupation, provided one is permitted to disagree with the author."),
    (r"history|historical (?:books|novels)", "History is often more interesting when one examines the evidence for the author's conclusions."),
)
# Only explicit departure, not 'good evening' alone, overrides a greeting.
PARTING = re.compile(r"i (?:must|should|ought to|had better|need to) (?:go|leave|be going|be off|get home|head home)(?: before (?:i|it|the|my|we) [a-z' ]{1,70}| now| soon)?", re.I)

def body(text):
    return normalized(text).strip(" ,.!?")

def reading_reply(raw, prior):
    if _QUOTED.search(raw) or inspect(raw):
        return None
    previous = re.split(r"(?<=[.!?])\s+", prior.strip())[-1]
    pending = bool(READ_QUESTION.search(previous))
    b = body(raw)
    explicit = re.fullmatch(r"(?:for pleasure,? )?i (?:mostly |chiefly |generally |usually )?(?:read|like reading|enjoy reading|prefer reading) (.+?)(?: for pleasure| in my spare time)?", b)
    fragment = re.fullmatch(r"(?:(?:mostly|chiefly|principally|for pleasure),? )?(.+)", b) if pending else None
    hit = explicit or fragment
    if not hit:
        return None
    for pattern, line in GENRES:
        if re.fullmatch(pattern, hit[1]):
            return "reading_genre", "books", line
    return None

# Deliberately narrow: permission to use an existing room furnishing,
# ordinary closure, or a greeting; not delegated tasks or new world facts.
SAFE = frozenset(("seat","warm","set_down","stay","air_open","air_close","air_shut","release","privacy","parting","thanks"))
def independent_moves(raw, indexes, recent):
    if inspect(raw) or _QUOTED.search(raw):
        return []
    pieces = clauses(raw)
    if len(pieces) < 2:
        return []
    found = []
    for i in indexes:
        if i < 0 or i >= len(pieces):
            continue
        part = pieces[i]
        # Do not convert the consequent of a hypothetical, reported
        # quotation or negated request into an actual permission.
        if i and re.match(r"^(?:if|unless|suppose|supposing|imagine|he said|she said|they said)\b", body(pieces[i-1])):
            continue
        move = recognize(part, None)
        if move and move.key in SAFE:
            line = next((s for s in move.lines if s not in recent), None)
            if line and not any(k == move.key for _, k, _ in found):
                found.append((i, move.key, line))
    return found[:2]
