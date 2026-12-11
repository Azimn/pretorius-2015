"""Alexa Prize-inspired competition among existing pure public repair proposals.

This is not a port of an upstream ranker. Established character routes have
already spoken or abstained before this selector is reached.
"""
from pach_grounding import resolve as ground_public, safe, Hit, Focus
from pach_narration import interpret as interpret_narration
from pach_donor_access import propose as donor_propose


def choose_public(raw, previous, focus, card, recent):
    """Return (hits, move, audit); only selected proposal may mutate visit state."""
    if not safe(raw):
        return None, None, []
    proposals = []
    hits = ground_public(raw, previous, focus, card)
    if hits:
        proposals.append(('grounding', hits, None, 3))
    narration = interpret_narration(raw, previous, focus)
    if narration:
        hits = (Hit('narration:' + narration.relation, narration.speech,
                    Focus('narration:' + narration.relation, narration.subject,
                          narration.speech, narration.stage),
                    act='question' if raw.rstrip().endswith('?') else 'statement'),)
        proposals.append(('narration', hits, None, 2))
    move = donor_propose(raw, recent)
    if move:
        proposals.append(('donor', None, move, 1 if not move.partial else 0))
    audit, eligible = [], []
    for source, hits, move, priority in proposals:
        speech = ' '.join(h.speech for h in hits) if hits else move.speech
        repeated = speech in recent or bool(hits and any(
            h.speech in recent or any(
                prior.startswith(h.speech + " ") or prior.endswith(" " + h.speech)
                for prior in recent
            ) for h in hits))
        # Same repetition guard as legacy for public opinions. The difference
        # is that rejecting one proposal no longer vetoes all other proposals.
        rejected = repeated
        audit.append({'source': source, 'priority': priority,
                      'rejected': 'repeated' if rejected else None})
        if not rejected:
            eligible.append((priority, hits, move))
    if not eligible:
        return None, None, audit
    _, hits, move = max(eligible, key=lambda item: item[0])
    return hits, move, audit
