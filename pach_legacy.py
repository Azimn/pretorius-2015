"""Reviewed legacy rule import. Existing authored replies, not acquired memories."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from time import perf_counter
from pach_gambit import GambitVisit, GAMBIT_MODE

LEGACY_MODE = "hybrid-legacy"
_DATA = json.loads((Path(__file__).resolve().parent / "authored/dialogue/donors/pach_legacy.json").read_text(encoding="utf-8"))
_RULES = tuple((row, re.compile(row["pattern"], re.I)) for row in _DATA["rules"])
_REPEAT = re.compile(r"(?:please,? )?(?:(?:can|could|would) you (?:repeat (?:that|what you (?:just )?said)|say that again)|say that again|repeat that)[.!?]?", re.I)
_QUOTES = re.compile(r'["“”]')


def legacy_match(text, has_history):
    # A whole utterance must match. No silent loss of a second speech act.
    if _QUOTES.search(text):
        return None
    normalized = text.rstrip(".!?").strip()
    for row, pattern in _RULES:
        if (row["context"] == "any" or has_history) and pattern.fullmatch(normalized):
            return row
    return None


class LegacyVisit(GambitVisit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode != LEGACY_MODE:
            raise ValueError(mode)
        super().__init__(individual, visitor, GAMBIT_MODE, generator, native)

    def _legacy_emit(self, text, reply, ident, reason, start, active=None):
        reply, trace = self._emit(text, reply, active, reason, start)
        trace["route"] = "legacy_rule"
        trace["retrieved"].insert(0, ident)
        return reply, trace

    def turn(self, text):
        text = text.strip()
        if not text or len(text) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        if self.history and _REPEAT.fullmatch(text):
            # AIML THAT / RiveScript previous-output-inspired: repeat the actual
            # previous public reply, not an unused model candidate.
            return self._legacy_emit(text, self.history[-1][1], "legacy.repeat_previous",
                                     "explicit requested repetition", start, self._active_disposition)
        row = legacy_match(text, bool(self.history))
        if row and row["reply"] not in {spoken for _, spoken in self.history[-2:]}:
            # Preserve immediate topical context only for genuine local repair
            # and challenge; reset it for personal questions and social turns.
            active = self._active_disposition if row["id"].split(".")[0] in ("repair", "argument") else None
            if active is None:
                self._used_followups.clear()
            # Restart is a conversational reset, never erasure of visitor reports.
            if row["id"] == "repair.restart":
                active = None
                self._used_followups.clear()
                self._last_gambit = None
            return self._legacy_emit(text, row["reply"], "legacy." + row["id"],
                                     "reviewed donor whole-turn match", start, active)
        return super().turn(text)
