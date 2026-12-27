"""One reason for a previously delivered music preference response."""
import re
from pach_music_response import MusicResponseVisit, MUSIC
from pach_motive_reciprocal import single_question
from pach_observation import clean

MUSIC_REASON = "hybrid-integrated-music-reason-offline"
PREFERENCE_REASON = re.compile(r"why do you (?:prefer|like) chamber music", re.I)
DISLIKE_REASON = re.compile(r"why do you (?:dislike|avoid) loud music", re.I)

class MusicReasonVisit(MusicResponseVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._music_reason = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._music_reason = self._music_reason, None
        raw = text.strip()
        reply, trace = super().turn(text)
        if trace.get("route") == "music_response":
            self._music_reason = (self._question_binding(), trace["answer_kind"])
        if not (pending and pending[0] == prior and single_question(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        body = clean(raw)
        kind = pending[1]
        if kind in ("orchestra", "dull") and PREFERENCE_REASON.fullmatch(body):
            reason, line = "chamber", MUSIC["why"]
        elif kind in ("loud", "dislike") and DISLIKE_REASON.fullmatch(body):
            reason = "volume"
            line = "If the music prevents conversation, I regard that as a defect in the entertainment."
        else:
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="music_reason", superseded_route="repair",
                     retrieved=["preference_bank:music:reason:" + reason],
                     covered=[0], unhandled=[], subject="music", answer_kind=reason,
                     basis_kind=kind, basis_reply=prior[2][1],
                     answer_source="authored/dialogue/preference_bank.json + authored reason",
                     origin=MUSIC["source"], verified_fact=False, commitment_created=False)
        return line, trace
