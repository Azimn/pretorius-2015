"""Opt-in integration of reviewed legacy rules and scientist-first listening.

The original modes are controls. The offline variant makes no model calls.
"""
import re
from time import perf_counter
from pach_character import _DISAGREE, _INITIATE
from pach_gambit import GambitVisit, _YIELD, _REFUSAL
from pach_legacy import LegacyVisit, LEGACY_MODE, legacy_match, _REPEAT
from pach_listening import ListeningVisit, LISTENING_MODE, social_move, contextual_challenge

INTEGRATED = "hybrid-integrated"
OFFLINE = "hybrid-integrated-offline"
LEGACY_OFFLINE = "hybrid-legacy-offline"
LISTENING_OFFLINE = "hybrid-listening-offline"

def forbidden_generator(messages):
    raise AssertionError("offline control attempted inference")

def disable_model(visit):
    # Use the original Visit offline branch, not a model stub returning a line.
    visit.mode = "hybrid-offline"
    return visit

_TASTES = {"music", "literature", "solitude", "cigars", "theatre", "indulgence"}
_CERTAINTY = {
    "taste": ("Of my own tastes? Fairly certain.", "I don't insist that you share them."),
    "evidence": ("Not sufficiently to dispense with the evidence.", "I should want another observation."),
    "opinion": ("That is my present opinion.", "I reserve the right to change my mind."),
    "unknown": ("About which point?", "Which particular assertion do you mean?"),
}
# Closed whole-turn preference reports, not a general sentiment classifier.
_PREFERENCE = re.compile(
    r"i (?:rather |quite |particularly )?(?P<verb>like|enjoy|prefer|dislike|"
    r"do not care for|don't care for|do not like|don't like) "
    r"(?P<topic>music|novels|fiction|reading|the theatre|the theater|solitude|"
    r"being alone|tea|gin|cigars)[.!]?", re.I)
_PREFERENCE_REPLY = {
    "music": ("I find music agreeable too. In reasonable quantities.", "A matter of taste, of course."),
    "novels": ("An agreeable occupation. The author has rather more liberty than a scientist.", "Then we needn't spend the evening discussing novels."),
    "fiction": ("A little invention is an agreeable thing.", "A matter of taste, of course."),
    "reading": ("A book is very agreeable company on occasion.", "There are other ways of spending an evening."),
    "the theatre": ("I do too. A good performance is well worth an evening.", "Then I shall spare you the overture."),
    "the theater": ("I do too. A good performance is well worth an evening.", "Then I shall spare you the overture."),
    "solitude": ("There is a good deal to be said for it.", "One can have too much of it."),
    "being alone": ("There is a good deal to be said for it.", "One can have too much of it."),
    "tea": ("A perfectly respectable choice.", "Then I shall not press the matter."),
    "gin": ("I am rather partial to it myself.", "Quite. One needn't share every weakness."),
    "cigars": ("An agreeable indulgence.", "Quite. I won't press one upon you."),
}
_NEGATIVE = {"dislike", "do not care for", "don't care for", "do not like", "don't like"}

def certainty_kind(active, previous):
    if active is None:
        # A question, acknowledgment, generated assertion, or social act
        # is not sufficient evidence of a known proposition.
        return "unknown"
    if previous.endswith("?"):
        return "unknown"
    if active.key in _TASTES:
        return "taste"
    if active.key == "evidence":
        return "evidence"
    return "opinion"

class IntegratedVisit(ListeningVisit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode not in (INTEGRATED, OFFLINE):
            raise ValueError(mode)
        super().__init__(individual, visitor, LISTENING_MODE,
                         forbidden_generator if mode == OFFLINE else generator, native)
        if mode == OFFLINE:
            disable_model(self)
        self._gambits_used = set()
        self._declined = set()
        self._last_gambit = None

    def _choose_subject(self, text, start, reason):
        # Reuse the original authored invitation behavior; no autonomous initiative.
        return GambitVisit._choose_subject(self, text, start, reason)

    def _legacy(self, text, reply, ident, start, active=None, reason="reviewed donor match"):
        return LegacyVisit._legacy_emit(self, text, reply, ident, reason, start, active)

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        active = self._active_disposition
        recent = {spoken for _, spoken in self.history[-2:]}
        previous = self.history[-1][1] if self.history else ""
        # Requested repetition is allowed; preserve the actual public reply.
        if self.history and _REPEAT.fullmatch(text):
            return self._legacy(text, previous, "legacy.repeat_previous", start, active,
                                "explicit requested repetition")
        # Privacy and topic release outrank gambits and donor replies.
        move = social_move(text)
        if move or (self._last_gambit and _REFUSAL.fullmatch(text)):
            if self._last_gambit:
                self._declined.add(self._last_gambit)
            self._last_gambit = None
            if move:
                return self._social(text, move, start)
            self._used_followups.clear()
            return self._emit(text, "Very well. I won't insist.", None, "gambit declined", start)
        if _INITIATE.fullmatch(text) or _YIELD.fullmatch(text):
            return self._choose_subject(text, start, "visitor explicitly invited subject choice")
        self._last_gambit = None
        row = legacy_match(text, bool(self.history))
        if row and row["id"] == "argument.sure":
            kind = certainty_kind(active, previous)
            reply = next((x for x in _CERTAINTY[kind] if x not in recent), None)
            if reply is not None:
                return self._legacy(text, reply, "legacy.argument.sure." + kind, start,
                                    active if kind != "unknown" else None, "context-sensitive certainty")
            # Do not fall through to the known wrong scientific answer.
            return super().turn(text)
        if row and row["reply"] not in recent:
            keep = row["id"].split(".")[0] in ("repair", "argument")
            if row["id"] in ("repair.restart", "repair.personal"):
                keep = False
            if not keep:
                self._used_followups.clear()
            return self._legacy(text, row["reply"], "legacy." + row["id"], start,
                                active if keep else None)
        # Prevent an indirect objection and direct disagreement from selecting
        # the identical whole authored reply on consecutive turns.
        if active and _DISAGREE.fullmatch(text) and active.disagreement in recent:
            self._used_followups.add("disagreement")
            reply = next((x for x in (active.reason, "We needn't agree about it.") if x not in recent), None)
            if reply:
                return self._emit(text, reply, active, "alternate contextual disagreement", start)
        if active and contextual_challenge(text, active) and active.disagreement in recent:
            self._used_followups.add("indirect_challenge")
            reply = next((x for x in (active.reason, "We needn't agree about it.") if x not in recent), None)
            if reply:
                return self._emit(text, reply, active, "alternate indirect objection", start)
        pref = _PREFERENCE.fullmatch(text)
        if pref:
            pair = _PREFERENCE_REPLY[pref["topic"].casefold()]
            reply = pair[int(pref["verb"].casefold() in _NEGATIVE)]
            if reply not in recent:
                self._used_followups.clear()
                reply, trace = self._emit(text, reply, None, "visitor-owned preference", start)
                trace["route"] = "authored_preference"
                trace["retrieved"] = ["preference:" + pref["topic"].casefold()]
                return reply, trace
        return super().turn(text)
