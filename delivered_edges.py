"""A discourse topic is not a license for every rejoinder in its repertoire.

Reviewed edges certify the actual immediately delivered authored turn.
The registry is intentionally sparse: opt in other topic domains only
after paired positive and incompatible-predecessor tests. No memory writes.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Edge:
    follow: str
    predecessors: frozenset[str]
    clarification: str
    spoken_cues: tuple[str, ...] = ()

EDGES = {
    e.follow: e for e in (
        Edge("science_failure_follow",
             frozenset({"science_failure", "science_failure_follow"}),
             "Discouraged by what, precisely?"),
        Edge("visitor_goodnews_follow", frozenset({"visitor_goodnews"}),
             "What has prompted that feeling, precisely?"),
        Edge("theatre_seen", frozenset({"play", "theatre_recommend"}),
             "Which play are you referring to?",
             ("An Ideal Husband", "Have you seen it?")),
        Edge("book_read", frozenset({"book_recommend"}),
             "Which book do you mean?",
             ("Have you read Hoffmann's tales?",)),
    )
}

@dataclass(frozen=True)
class DeliveredTurn:
    key: str
    visitor: str
    ordinal: int
    visitor_text: str
    speech: str

def capture(key, visitor, history, raw, line, trace, rules, normalize):
    """Only a selected complete authored entry can open a reviewed edge."""
    if not any(spoken_for(e, key, line) for e in EDGES.values()):
        return None
    if (not history or history[-1] != (raw,line) or trace.get("calls") != 0
            or trace.get("route") != "conversation_access"
            or trace.get("retrieved") != ["access:" + key]):
        return None
    item = rules.get(key)
    if not item or line not in item[3] or not item[2].fullmatch(normalize(raw)):
        return None
    return DeliveredTurn(key, visitor, len(history), raw, line)

def spoken_for(edge, key, line):
    # Some predecessor entries have an alternative that names a work
    # without actually asking about it. Evaluate the delivered wording.
    return key in edge.predecessors and all(cue in line for cue in edge.spoken_cues)

def reachable(follow, receipt, visitor, history):
    """None means unreviewed edge, bool means evaluated explicit edge."""
    edge=EDGES.get(follow)
    if edge is None:
        return None
    return bool(receipt and spoken_for(edge, receipt.key, receipt.speech)
                and receipt.visitor == visitor and receipt.ordinal == len(history)
                and history and history[-1] == (receipt.visitor_text,receipt.speech))
