"""A bounded experimental control and uptake of its reported result."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_sensory_inquiry import SensoryInquiryVisit

SENSORY_FOLLOWTHROUGH = "hybrid-integrated-sensory-followthrough-offline"

# The surface, observation source, and hypothesis stay separate. A result is
# only offered admission to this rejoinder, never to the world's fact store.
_CONTROLS = (
    ("an echo", "shelves", r"would (?:bare|empty) shelves (?:change what i heard|make a difference)",
     "Quite possibly. A bare room can throw the sound back more plainly. If you can repeat it, change the shelves and nothing else."),
    ("an echo", "curtains", r"would (?:the )?curtains (?:make a difference|soften (?:the sound|the echo))",
     "Yes, the cloth can muffle what comes back. If you can make the sound again, change only the curtains. One alteration will do."),
    ("an echo", "carpet", r"(?:could|would) (?:the |a )?carpet (?:soften|dull) (?:the sound|the echo)",
     "It could soften what the floor sends back. A carpet needn't make the source any quieter to make the room quieter."),
    ("a reflection", "position",
     r"(?:would (?:moving sideways|changing my angle) (?:make a difference|alter what i saw)|"
     r"what if i (?:changed where i stood|moved sideways))",
     "Yes. Leave the light where it is and take a step to one side. A reflection may slip out of sight while its source remains quite undisturbed."),
)
_RESULTS = {
    "shelves": (
        (r"it sounded (?:sharper|clearer) with the shelves (?:empty|bare)",
         "Sharper with the shelves bare. Useful, though I'd still put the same sound in a different part of the room before I called it an echo."),
    ),
    "curtains": (
        (r"it sounded (?:duller|fainter|quieter) with the curtains (?:drawn|closed)",
         "Duller with the curtains drawn. That tells us something about the room. I should like to know whether the first sound softened, or only what came after it."),
    ),
    "carpet": (
        (r"it (?:sounded|was) (?:much )?(?:duller|fainter|quieter) with the carpet (?:down|laid)",
         "So you heard it more faintly with the carpet down. If the first sound was as sharp as before, I'd pay particular attention to what followed it."),
    ),
    "position": (
        (r"it (?:shifted|moved) (?:when i moved|as i stepped aside|when i stepped sideways)",
         "It moved when you did. That makes a reflection rather more interesting. I'd find the angle where it vanishes before I troubled to name the source."),
        (r"it (?:stayed in the same place|remained where it was|did not move)",
         "It stayed put, then. A reflection is still possible, but this doesn't tell us where the light came from. I'd look for its source before moving any glass."),
    ),
}
_CONTROLS = tuple((cause, arm, re.compile(pattern, re.I), response)
                  for cause, arm, pattern, response in _CONTROLS)
_RESULTS = {arm: tuple((re.compile(pattern, re.I), response) for pattern, response in variants)
            for arm, variants in _RESULTS.items()}


class SensoryFollowthroughVisit(SensoryInquiryVisit):
    """Preserve all parent speech except a matched, adjacent repair."""

    result_rules = _RESULTS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._pending_control = None

    def turn(self, text):
        pending, self._pending_control = self._pending_control, None
        raw = text.strip()
        previous = self._sensory if raw and len(raw) <= 1200 else None
        if previous is None:
            self._sensory = None
        reply, trace = super().turn(text)
        if (not raw or len(raw) > 1200 or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not self.history
                or self.history[-1] != (raw, reply)
                or len(clauses(raw)) != 1 or _QUOTED.search(raw)):
            return reply, trace

        body = clean(self._recognition_text(raw))
        if previous and previous.cause and raw.endswith("?"):
            for cause, arm, rule, line in _CONTROLS:
                if previous.cause == cause and rule.fullmatch(body):
                    self._pending_control = (arm, previous)
                    return self._record(raw, line, trace, "control", arm, previous)
        if pending and not raw.endswith("?"):
            arm, report = pending
            for rule, line in self.result_rules[arm]:
                if rule.fullmatch(body):
                    return self._record(raw, line, trace, "reported_result", arm, report)
        return reply, trace

    def _record(self, raw, line, trace, stage, arm, report):
        self.history[-1] = (raw, line)
        trace.update(route="sensory_followthrough", retrieved=["control:" + arm],
                     superseded_route="repair", covered=[0], unhandled=[],
                     stage=stage, experimental_control=arm,
                     report={"detail": report.detail, "modality": report.kind,
                             "source": "visitor_report"},
                     proposed_cause=report.cause, cause_confirmed=False)
        return line, trace
