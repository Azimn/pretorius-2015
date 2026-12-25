"""Portable graph admission: one delivered node, one eligible utterance, one edge.

A match grants wording only. No claims, commitments, actions or identity changes.
The caller owns the exact public history and the pre-turn binding.
"""
import re
from pach_motive_reciprocal import single_question
from pach_observation import clean

def select_edge(pending, before, raw, reply, trace, history, graph):
    if not (pending and pending[0] == before and single_question(raw)
            and trace.get("route") == "repair" and trace.get("calls") == 0
            and history and history[-1] == (raw, reply)):
        return None
    _, key, origin = pending
    candidates = [edge for edge in graph.get(key, ())
                  if re.fullmatch(edge[0], clean(raw), re.I)]
    # Ambiguous routes are not resolved by insertion order.
    if len(candidates) != 1:
        return None
    return key, origin, candidates[0]
