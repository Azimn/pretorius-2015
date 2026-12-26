"""Recover a named authored preference on a genuine subject pivot, without guessing."""
import json
import re
from pathlib import Path

from pach_motive_reciprocal import single_question
from pach_observation import clean
from pach_terminal_clarification import TerminalClarificationVisit

PREFERENCE_PIVOT = "hybrid-integrated-preference-pivot-offline"
SOURCE = Path(__file__).resolve().parent / "authored/dialogue/preference_bank.json"
# Only registered, independently authored preferences are addressable here.
MUSIC = next(row for row in json.loads(SOURCE.read_text())["entries"] if row["subject"] == "music")
NAMED = re.compile(
    r"(?:what do you think (?:of|about) chamber music|do you like chamber music|"
    r"how do you feel about chamber music|what is your opinion (?:of|on) chamber music|"
    r"what (?:sort|kind) of music do you like)", re.I)
WHY = re.compile(r"why|why do you say that|why is that", re.I)


class PreferencePivotVisit(TerminalClarificationVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._preference_pivot = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._preference_pivot = self._preference_pivot, None
        raw = text.strip()
        reply, trace = super().turn(text)
        if not (single_question(raw) and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)):
            return reply, trace
        body = clean(raw)
        if NAMED.fullmatch(body):
            kind = "answer"
        elif pending == prior and pending is not None and WHY.fullmatch(body):
            kind = "why"
        else:
            return reply, trace
        line = MUSIC[kind]
        self.history[-1] = (raw, line)
        if kind == "answer":
            self._preference_pivot = self._question_binding()
        trace.update(route="preference_pivot", superseded_route="repair",
                     retrieved=["preference_bank:music:" + kind],
                     covered=[0], unhandled=[], subject="music", answer_kind=kind,
                     answer_source="authored/dialogue/preference_bank.json",
                     origin=MUSIC["source"], verified_fact=False,
                     commitment_created=False)
        return line, trace
