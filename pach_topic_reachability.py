"""Conversation-key selection adapted from adv3Lite actor.t.

The existing visit state supplies the active topic and preceding delivered
line. No independent dialogue history or new world authority is introduced.
A contextual entry is reachable for an input only if that entry wins the
same selection used to deliver the response.
"""
from dataclasses import dataclass
from dialogue_acts import detect
from topic_reachability import TopicState, TopicEntry, select as choose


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
    question = raw.rstrip().endswith("?")
    act = detect(raw)
    state = TopicState(context.topic, frozenset({context.spoken}),
                       context.used, context.recent, context.allowed)
    entries = []
    for index, move in enumerate(moves):
        ident, topic, kind, pattern, reply = move
        row = rows[ident]
        after = row.get("after")
        enabled = not (row.get("question_only", bool(after)) and not question
                       or row.get("statement_only") and question
                       or kind == "question" and context.depth == 0)
        entries.append(TopicEntry(ident, topic, move,
                                  keys=frozenset({after}) if after else frozenset(),
                                  enabled=enabled, once=ident,
                                  matched=bool(pattern.fullmatch(body) or act in row.get("acts", ())),
                                  priority=0 if after else -index,
                                  response=reply if row.get("layer") == "detail" else None))
    winner = choose(entries, state)
    return winner.value if winner else None


def is_reachable(ident, rows, moves, context, raw, body):
    winner = select(rows, moves, context, raw, body)
    return winner is not None and winner[0] == ident
