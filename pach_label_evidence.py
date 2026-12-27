"""Scoped opinion reconsideration from reported label and register evidence."""
from dataclasses import dataclass
import re

from pach_habits import clauses
from pach_observation import clean, _QUOTED
from pach_opinions500 import BANK
from pach_reflection_retrial_result import ReflectionRetrialResultVisit

LABEL_EVIDENCE = "hybrid-integrated-label-evidence-offline"

@dataclass(frozen=True)
class LabelCase:
    topic: str
    attached: str
    loose: str
    matching: str
    mismatch: str
    finding: str
    unattached: str
    linked: str
    conflict: str
    unrelated: str

CASES = (
    LabelCase(
        "unlabelled jar",
        r"i found a label fixed to the base of the jar|there is a label attached to the bottom of the jar",
        r"i found a loose label beside the jar",
        r"the number on the label matches the number in the ledger|the label number agrees with the ledger entry",
        r"the number on the label does not match the number in the ledger",
        "Ah! Then we have something to look up. Does its number agree with the ledger?",
        "A label beside a jar is not a label on a jar. I should like to know what the ledger says, nevertheless.",
        "Then I needn't object to examining the entry on that account. A number is a means of finding the history, not a guarantee of the contents.",
        "How very inconvenient. Leave the jar apart until we know why the numbers differ.",
        "That accounts for the label, not its association with the jar. I should still keep the jar apart.",
    ),
    LabelCase(
        "spare parts without labels",
        r"i found labels attached to each of the parts|each part has a label attached",
        r"i found loose labels in the drawer",
        r"the numbers on the labels match the numbers in the inventory|the label numbers agree with the inventory entries",
        r"the numbers on the labels do not match the numbers in the inventory",
        "Rather better than guessing from their shapes. Do the numbers agree with the inventory?",
        "Loose labels have much the same disadvantage as loose parts. See whether they correspond with the inventory.",
        "In that case I should consult the inventory before trying to fit anything. We have a promising means of identification, at least.",
        "Then I wouldn't put anything back on the strength of those labels. The inventory deserves an examination.",
        "A set of numbers in a book doesn't tell us which loose label belongs to which part. We are not quite out of the difficulty.",
    ),
)

class LabelEvidenceVisit(ReflectionRetrialResultVisit):
    """A delivered opinion opens one evidence turn; then one matching record turn."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._label_pending = None

    def _binding(self):
        return self.visitor, len(self.history), self.history[-1] if self.history else None

    def turn(self, text):
        pending, self._label_pending = self._label_pending, None
        prior = self._binding()
        raw = text.strip()
        reply, trace = super().turn(text)
        if (trace.get("route") == "opinion500" and len(clauses(raw)) == 1
                and not _QUOTED.search(raw) and self.history[-1] == (raw, reply)):
            for spec in CASES:
                card = BANK[spec.topic]
                if reply == card.speech and trace.get("retrieved") in (
                        [card.id + ":exact"], [card.id + ":semantic"]):
                    self._label_pending = (self._binding(), spec, raw, None, None)
                    break
        if (not pending or pending[0] != prior or trace.get("route") != "repair"
                or trace.get("calls") != 0 or not raw or len(raw) > 1200
                or raw.endswith("?") or _QUOTED.search(raw) or len(clauses(raw)) != 1
                or self.history[-1] != (raw, reply)):
            return reply, trace
        _, spec, origin, finding, attached = pending
        body = clean(self._recognition_text(raw))
        match = lambda pattern: re.fullmatch(pattern, body, re.I) is not None
        outcome = None
        if finding is None:
            if match(spec.attached):
                attached, line = True, spec.finding
            elif match(spec.loose):
                attached, line = False, spec.unattached
            else:
                return reply, trace
            finding, stage = raw, "label_report"
            self._label_pending = ((self.visitor, len(self.history), (raw, line)),
                                   spec, origin, finding, attached)
        else:
            stage = "register_report"
            if match(spec.matching):
                outcome, line = "reported_match", spec.linked if attached else spec.unrelated
            elif match(spec.mismatch):
                outcome, line = "reported_mismatch", spec.conflict
            else:
                return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="label_evidence", superseded_route="repair",
                     covered=[0], unhandled=[], retrieved=[BANK[spec.topic].id],
                     stage=stage, original_opinion_input=origin, label_report=finding,
                     attachment_reported=attached, register_report=raw if outcome else None,
                     outcome=outcome, recommendation_reconsidered=bool(attached and outcome=="reported_match"),
                     identification_verified=False, outcome_source="visitor_report")
        return line, trace
