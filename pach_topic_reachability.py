"""Conversation-key selection adapted from adv3Lite actor.t.

The existing visit state supplies the active topic and preceding delivered
line. No independent dialogue history or new world authority is introduced.
A contextual entry is reachable for an input only if that entry wins the
same selection used to deliver the response.
"""
from dataclasses import dataclass
from dialogue_acts import detect


@dataclass(frozen=True)
class Context:
    topic: str
    spoken: str
    depth: int
    allowed: bool
    used: frozenset
    recent: frozenset = frozenset()


def select(rows, moves, context, raw, body):
    """Prefer active conversation-key matches over topic-wide fallbacks.

    Rows with an 'after' key require the actual preceding delivered line.
    Existing topic-wide entries retain their authored ordering. Conflicting
    equally specific node entries abstain instead of choosing arbitrarily.
    """
    if context is None or not context.allowed:
        return None
    keyed, general = [], []
    question = raw.rstrip().endswith("?")
    act = detect(raw)
    for move in moves:
        ident, topic, kind, pattern, reply = move
        if topic != context.topic or ident in context.used:
            continue
        row = rows[ident]
        if row.get("layer") == "detail" and reply in context.recent:
            continue
        after = row.get("after")
        if after and context.spoken != after:
            continue
        if row.get("question_only", bool(after)) and not question:
            continue
        if row.get("statement_only") and question:
            continue
        if kind == "question" and context.depth == 0:
            continue
        if not (pattern.fullmatch(body) or act in row.get("acts", ())):
            continue
        (keyed if after else general).append(move)
    if keyed:
        return keyed[0] if len(keyed) == 1 else None
    return general[0] if general else None


def is_reachable(ident, rows, moves, context, raw, body):
    winner = select(rows, moves, context, raw, body)
    return winner is not None and winner[0] == ident
