"""A one-turn correction to the doctor’s actual first/second-sound distinction."""
import re

from pach_observation import _QUOTED, clean
from pach_sensory_followthrough import SensoryFollowthroughVisit

ACOUSTIC_CORRECTION = "hybrid-integrated-acoustic-correction-offline"

_NO_SECOND = (
    r"(?:there (?:was no|wasn't a) second sound|(?:i )?(?:only heard|heard only) one sound|"
    r"no second sound)(?: at all)?"
)
_CONTINUOUS = r"(?:the (?:hum|noise|sound)|it) (?:just )?(?:went on(?: and on)?|carried on|never stopped)"
_CORRECTION = re.compile(
    rf"{_NO_SECOND}(?:, doctor)?(?:(?:[.!] +|,? and +)(?P<continuous>{_CONTINUOUS}))?[.]?",
    re.I,
)


class AcousticCorrectionVisit(SensoryFollowthroughVisit):
    """Take up a reported negative result without revising world facts."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._pending_correction = None

    def turn(self, text):
        prior, self._pending_correction = self._pending_correction, None
        pending = self._pending_control
        raw = text.strip()
        reply, trace = super().turn(text)
        # Only the curtains result actually introduces a first/later sound
        # distinction. Bind the rejoinder to that spoken output.
        if (pending and trace.get("route") == "sensory_followthrough"
                and trace.get("stage") == "reported_result"
                and trace.get("experimental_control") == "curtains"):
            self._pending_correction = pending
        if (not prior or not raw or len(raw) > 1200 or trace.get("route") != "repair"
                or trace.get("calls") != 0 or raw.endswith("?") or _QUOTED.search(raw)
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace
        match = _CORRECTION.fullmatch(clean(self._recognition_text(raw)).replace("’", "'"))
        if not match:
            return reply, trace
        arm, report = prior
        # Lack of a separately audible return is not proof the room
        # reflected no sound. Keep the concession about this comparison.
        continuous = bool(match["continuous"])
        line = ("One continuous sound, then. That disposes of the second sound I was looking for."
                if continuous else "One sound, then. No distinct return that you could hear.")
        line += " I shan't call it an echo on the evidence of a curtain."
        reply, trace = self._record(raw, line, trace, "reported_correction", arm, report)
        trace.update(route="acoustic_correction", heard_separate_return=False,
                     continuous_sound_reported=continuous)
        return reply, trace
