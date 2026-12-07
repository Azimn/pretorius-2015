"""Bounded conversational access to independent moves and spoken questions.

No speculative execution, no private disclosure, and no second engine turn.
Whole-turn identity protection remains authoritative.
"""
import re
from pach_habits import clauses, recognize
from pach_observation import _QUOTED
from pach_identity_boundary import inspect, normalized, qualified_taste

READ_QUESTION = re.compile(r"(?:do you read(?: much)?|what (?:do you|sort of (?:books|things) do you|kind of books do you) (?:read|like|enjoy|prefer)|what (?:have you been|are you) reading)\?", re.I)
GENRES = (
    (r"detective (?:stories|fiction|novels)|myster(?:y (?:stories|novels)|ies)|crime fiction", "A mystery is considerably more interesting when the clues have been honestly placed."),
    (r"stage scripts|stage directions|scripts|plays|play scripts|drama", "A play is a curious thing to read. One supplies an entire company of actors oneself."),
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

_RETURN = re.compile(r"(?:what (?:are you reading(?: at the moment| just now)?|do you (?:usually|ordinarily) read|do you like reading)|what about you|is that what you meant|do you enjoy that)", re.I)
_NO = re.compile(r"(?:not much|very little|hardly at all|no(?:,? i (?:don't|do not))?|i (?:don't|do not) read much)", re.I)

def _reading_genre(part, pending):
    if part.rstrip().endswith("?"):
        return None
    b = body(part)
    explicit = re.fullmatch(r"(?:for pleasure,? )?i (?:mostly |chiefly |generally |usually )?(?:read|like reading|enjoy reading|prefer reading) (.+?)(?: for pleasure| in my spare time| for a living)?", b)
    fragment = re.fullmatch(r"(?:(?:mostly|chiefly|principally|for pleasure),? )?(.+?)(?:,? (?:if i can stay awake|for pleasure|for a living|at the moment))?", b) if pending else None
    hit = explicit or fragment
    if not hit:
        return None
    for pattern, line in GENRES:
        if re.fullmatch(pattern, hit[1]):
            return line
    return None

def reading_reply(raw, prior):
    if _QUOTED.search(raw) or inspect(raw):
        return None
    previous = re.split(r"(?<=[.!?])\s+", prior.strip())[-1]
    pending = bool(READ_QUESTION.search(previous))
    parts = clauses(raw)
    if len(parts) > 1 and not pending:
        return None
    hits = {_reading_genre(part, pending) for part in parts} - {None}
    if len(hits) != 1:
        if not hits and pending and len(parts) == 1 and _NO.fullmatch(body(raw)) and not raw.endswith("?"):
            return "reading_genre", "books", "No obligation. A book is poor company when one reads it to satisfy somebody else."
        return None
    questions = [body(part) for part in parts if part.endswith("?")]
    if any(not _RETURN.fullmatch(q) for q in questions):
        return None
    line = next(iter(hits))
    if "is that what you meant" in questions:
        line = "Yes, precisely. " + line
    if any(q not in {"is that what you meant", "do you enjoy that"} for q in questions):
        line += " For my own pleasure, I keep returning to Hoffmann."
    return "reading_genre", "books", line

def taste_reply(raw, prior):
    if inspect(raw) or _QUOTED.search(raw):
        return None
    parts = clauses(raw)
    request = qualified_taste(parts[-1]) if parts else None
    if not request:
        return None
    pending = bool(READ_QUESTION.search(prior))
    if len(parts) > 1 and (not pending or not all(_reading_genre(p, pending) for p in parts[:-1])):
        return None
    play = request["medium"] == "play"
    line = ("I don't know a play that answers to that description. I should hate to recommend one on the evidence of its title." if play else
            "I can't think of a book to suit that description. I should rather disappoint you here than send you home with the wrong book.")
    if len(parts) > 1:
        line = _reading_genre(parts[0], pending) + " " + line
    return "qualified_taste", "theatre" if play else "books", line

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
