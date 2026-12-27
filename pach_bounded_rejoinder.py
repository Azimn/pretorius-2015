"""Portable graph admission: one delivered node, one eligible utterance, one edge.

A match grants wording only. No claims, commitments, actions or identity changes.
The caller owns the exact public history and the pre-turn binding.
"""
import re
from pach_motive_reciprocal import single_question
from pach_observation import clean

def select_edge(pending, before, raw, reply, trace, history, graph, *, normalizer=None):
    if not (pending and pending[0] == before and single_question(raw)
            and trace.get("route") == "repair" and trace.get("calls") == 0
            and history and history[-1] == (raw, reply)):
        return None
    _, key, origin = pending
    candidates = [edge for edge in graph.get(key, ())
                  if re.fullmatch(edge[0], clean(raw), re.I)]
    # Only a failed literal match may try a narrowly scoped alternate surface.
    # Original utterance still governs all custody and single-question checks.
    used = None
    if not candidates and normalizer is not None:
        used = normalizer(clean(raw))
        if used is not None:
            candidates = [edge for edge in graph.get(key, ())
                          if re.fullmatch(edge[0], used, re.I)]
    # Ambiguous routes are not resolved by insertion order.
    if len(candidates) != 1:
        return None
    if used is not None:
        trace["inquiry_normalized"] = used
    return key, origin, candidates[0]
