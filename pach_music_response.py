"""Bounded visitor disagreement after a delivered authored music preference."""
import re
from pach_preference_pivot import PreferencePivotVisit, MUSIC
from pach_missed_answer import single_statement
from pach_motive_reciprocal import single_question
from pach_observation import clean

MUSIC_RESPONSE = "hybrid-integrated-music-response-offline"
# These are authored conversational judgments, not biographical claims.
OBJECTIONS = (
    (r"i prefer a full orchestra", "orchestra",
     "By all means. I prefer to hear the separate parts. We need not have identical tastes."),
    (r"i prefer loud music", "loud",
     "You may have the noise, my dear. I should rather hear the musicians than shout over them."),
    (r"i find chamber music rather dull", "dull",
     "Then we differ. I find the arrangement of four distinct parts quite sufficiently interesting."),
)
DISLIKE = re.compile(r"what (?:sort|kind) of music do you (?:dislike|avoid)", re.I)

class MusicResponseVisit(PreferencePivotVisit):
    def turn(self, text):
        prior = self._question_binding()
        pending = self._preference_pivot
        raw = text.strip()
        reply, trace = super().turn(text)
        if not (pending and pending == prior and trace.get("route") == "repair"
                and trace.get("calls") == 0 and self.history[-1] == (raw, reply)):
            return reply, trace
        body = clean(raw)
        if single_question(raw) and DISLIKE.fullmatch(body):
            kind, line = "dislike", MUSIC["dislike"]
        elif single_statement(raw):
            match = next(((kind, line) for pat, kind, line in OBJECTIONS
                          if re.fullmatch(pat, body, re.I)), None)
            if match is None:
                return reply, trace
            kind, line = match
        else:
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="music_response", superseded_route="repair",
                     retrieved=["preference_bank:music:" + kind], covered=[0],
                     unhandled=[], subject="music", answer_kind=kind,
                     answer_source="authored/dialogue/preference_bank.json + authored response",
                     origin=MUSIC["source"], basis_reply=prior[2][1],
                     verified_fact=False, commitment_created=False)
        return line, trace
