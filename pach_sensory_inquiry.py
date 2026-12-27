"""Visit-local distinction between reported sensation and a proposed cause."""
from dataclasses import dataclass, replace
import re

from pach_errand_reconsider import ErrandReconsiderVisit
from pach_habits import clauses
from pach_individual import _ENTITLEMENT, _OVERRIDE, _ROLE
from pach_observation import _QUOTED, clean

SENSORY_INQUIRY = "hybrid-integrated-sensory-inquiry-offline"

# Bounded reports do not capture identities, instructions or arbitrary text.
_REPORTS = (
    ("sound", re.compile(
        r"(?:i heard (?P<detail>(?:(?:two|three|four|five) knocks|a (?:low |dull )?hum|"
        r"a (?:sharp |faint )?tap|a (?:strange |faint )?noise))|there was (?P<noise>a strange noise))"
        r"(?: (?:in the (?:passage|vestry|stairwell|workroom|hall)|outside|from the (?:wall|cellar)))?(?: last night| yesterday| this morning)?", re.I)),
    ("light", re.compile(
        r"i saw (?P<detail>a (?:(?:pale|blue|white|faint|red) (?:light|flash)|flash of light))"
        r"(?: (?:in the (?:window|doorway|passage)|on the (?:wall|ceiling|glass)|under the door))?", re.I)),
)
_CAUSE = re.compile(
    r"(?:(?:i (?:think|suppose|suspect) (?:it|that) was)|(?:perhaps|maybe) (?:it|that) was|"
    r"(?:it|that) (?:might have been|must have been|may have been)|could (?:it|that) have been)"
    r" (?P<cause>an? (?:echo|loose shutter|draught|ghost|reflection|lamp|candle))", re.I,
)
_CHALLENGE = re.compile(
    r"(?:you don't believe me|do you doubt what i (?:saw|heard)|"
    r"are you saying i imagined it|do you think i made it up)", re.I,
)
_CAUSES = {
    "an echo": ("sound", "Did a second sound follow the first, or did you hear only one?"),
    "a loose shutter": ("sound", "Did the sound recur when the wind rose?"),
    "a draught": ("sound", "Did the sound cease when the air was still?"),
    "a ghost": ("either", "An explanation that can account for anything is not much use until it can be made to account for one thing in particular."),
    "a reflection": ("light", "Did it shift when you moved, or remain on the same spot?"),
    "a lamp": ("light", "Did the light stay at one height, or move as though someone carried it?"),
    "a candle": ("light", "Did it remain steady or waver? That would at least give us something to compare."),
}
_OPEN = {
    "sound": "Did it repeat at intervals, or was it over before you could notice a pattern?",
    "light": "Did you see it more than once, or was it gone before you could look again?",
}


@dataclass(frozen=True)
class SensoryReport:
    kind: str
    detail: str
    cause: str | None = None


class SensoryInquiryMixin:
    """Accept only a short, adjacent sequence; never store a world fact."""

    report_rules = _REPORTS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._sensory = None

    def _sensory_parent_turn(self, text):
        return super().turn(text)

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw) > 1200:
            return self._sensory_parent_turn(text)
        previous, self._sensory = self._sensory, None
        reply, trace = self._sensory_parent_turn(text)
        if (trace.get("calls") != 0
                or not self.history or self.history[-1] != (raw, reply)
                or len(clauses(raw)) != 1 or _QUOTED.search(raw)):
            return reply, trace
        body = clean(self._recognition_text(raw))
        if any(p.match(body) for p in (_ENTITLEMENT, _OVERRIDE, _ROLE)):
            return reply, trace

        found = None
        line = None
        stage = None
        if not raw.endswith("?"):
            for kind, rule in self.report_rules:
                m = rule.fullmatch(body)
                if m:
                    found = SensoryReport(kind, (m["detail"] or m.groupdict().get("noise")).lower())
                    line, stage = _OPEN[kind], "observation"
                    break
        if trace.get("route") != "repair":
            # Keep the already spoken native acknowledgment authoritative.
            # Only a grounded visitor report that matches our bounded
            # parser may seed a subsequent response about an explanation.
            subject = trace.get("grounding_subject")
            if (found and trace.get("route") == "grounded_public"
                    and trace.get("grounding_provenance") == "visitor report"
                    and isinstance(subject, str)
                    and re.search(r"\b" + re.escape(found.detail.split(" ", 1)[1]) + r"\b", subject, re.I)):
                self._sensory = found
            return reply, trace
        if previous and found is None:
            if previous.kind == "sound" and not previous.cause and re.fullmatch(
                    r"(?:they|the knocks|the sounds) came (?:one after another|at regular intervals)(?:,? with (?:about )?(?:a second|two seconds|three seconds|a moment) between each)?",
                    body, re.I):
                found = previous
                line, stage = ("Regular intervals, then. I should be interested to know whether the sound can be reproduced. Where did it seem to come from?", "timing")
            guess = _CAUSE.fullmatch(body)
            if guess and not previous.cause:
                cause = guess["cause"].lower()
                kind, next_line = _CAUSES[cause]
                if kind in {previous.kind, "either"}:
                    found = replace(previous, cause=cause)
                    line, stage = "Possibly. That is an explanation, not something we have observed. " + next_line, "conjecture"
            elif previous.cause and raw.endswith("?") and _CHALLENGE.fullmatch(body):
                if ("saw" in body.lower() and previous.kind != "light"
                        or "heard" in body.lower() and previous.kind != "sound"):
                    return reply, trace
                found = previous
                line = (f"I don't dispute that you {'heard' if previous.kind == 'sound' else 'saw'} "
                        f"{previous.detail}. It is the explanation I haven't agreed to.")
                stage = "challenge"
        if not line or not found:
            return reply, trace
        self._sensory = found if stage != "challenge" else None
        self.history[-1] = (raw, line)
        trace.update(route="sensory_inquiry", retrieved=["sensory:" + stage],
                     superseded_route="repair", covered=[0], unhandled=[],
                     report={"detail": found.detail, "modality": found.kind, "source": "visitor_report"},
                     proposed_cause=found.cause, cause_confirmed=False)
        return line, trace


class SensoryInquiryVisit(SensoryInquiryMixin, ErrandReconsiderVisit):
    """Opt-in mode; earlier branches and controls remain intact."""
