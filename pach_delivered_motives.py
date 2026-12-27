"""Reuse the offline motive experiments only for a delivered, adjacent question."""
import re
from dataclasses import replace

from pach_contextual_motives import contextual_motives_response
from pach_mixed_motives import mixed_motives_response
from pach_missed_answer import single_statement
from pach_motivation import ADDITIONAL
from pach_observation import clean
from pach_question_return import SLOTS
from pach_trade_motives import SLOTS as TRADES


def bind(raw, reply, trace):
    if trace.get("route") == "habit" and single_statement(raw):
        for slot in SLOTS + TRADES:
            if (reply == slot.question and trace.get("retrieved") == ["habit:" + slot.habit]
                    and re.fullmatch(slot.origin, clean(raw), re.I)):
                return replace(slot, answers=slot.answers + ADDITIONAL.get(slot.kind, ()))


def answer(slot, raw):
    if not single_statement(raw):
        return None
    qualified = contextual_motives_response(slot, raw)
    if qualified:
        pairs, line = qualified
        return "contextual_motives", line, [dict(answer_kind=k, context=c) for k, c in pairs]
    mixed = mixed_motives_response(slot, raw)
    if mixed:
        kinds, line = mixed
        return "mixed_motives", line, [dict(answer_kind=k) for k in kinds]
    for kind, pattern, line in slot.answers:
        if re.fullmatch(pattern, clean(raw), re.I):
            return "question_return", line, [dict(answer_kind=kind)]


def recall(pairs, raw):
    match = re.fullmatch(
        r"(?:which|what) (?:do|did) i (?:prefer|like) (?:on (quiet|busy) days|when it(?: is|'s) (quiet|busy))\??",
        raw, re.I)
    short = re.fullmatch(r"and (?:what about |on )?(quiet|busy) days\??", raw, re.I)
    if not (match or short):
        return None
    context = (short[1] if short else match[1] or match[2]).lower()
    if context not in dict(pairs):
        return None
    names = {"proofs": "reading proofs", "hand_type": "setting type by hand",
             "wages": "the wages", "sewing": "sewing the sections",
             "spines": "repairing damaged spines"}
    return context, f"You mentioned {names[dict(pairs)[context]]} on {context} days."
