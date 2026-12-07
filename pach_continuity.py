"""Opt-in correction uptake experiment. No new memory authority."""
import re
from pach_composed import ComposedVisit

CONTINUITY_MODE = "hybrid-continuity"
# The visitor explicitly marks a prior misunderstanding or repeated question.
_COMPLAINT = re.compile(
    r"\b(?:you (?:have |['’]ve )?asked me .{1,100}?(?:twice|already|before)"
    r"|you (?:have |['’]ve )?already asked(?: me)?"
    r"|i (?:have |['’]ve )?already (?:answered|told you)"
    r"|i told you\b|you misunderstood\b|you (?:have |['’]ve )?misunderstood\b"
    r"|that(?: is|['’]s) not what i meant\b)", re.I)
_REPORT = re.compile(r"\bi (?:already )?told you (?:that )?([^.!?]+)[.!]", re.I)
_DIRECT = re.compile(
    r"(?:^|[.!]\s*)(?:what (?:difference|does that mean|do you make|does that tell)"
    r"|why\b|how (?:does|would|can) (?:that|this)\b|does that (?:change|matter))[^?]*\?\s*$", re.I)
_QUOTED = re.compile(r'["“”]')
_REPAIR = "Quite. I haven't a satisfactory explanation for that yet."
_ACK = "Quite right. I misunderstood you."


def correction_context(text, history):
    # This is explicit conversational framing, not a truth claim about the past.
    if not history or _QUOTED.search(text) or not _COMPLAINT.search(text):
        return None
    report = _REPORT.search(text)
    return {"visitor_report": report[1].strip() if report else None,
            "direct_request": bool(_DIRECT.search(text))}


class ContinuityVisit(ComposedVisit):
    def __init__(self, individual, visitor, mode, generator=None, native=None):
        if mode != CONTINUITY_MODE:
            raise ValueError(mode)
        super().__init__(individual, visitor, "hybrid-composed", generator, native)
        self._correction = None

    def _call(self, text, guides, report, trace):
        if self._correction:
            guides = [*guides,
                      "The visitor is explicitly correcting your understanding or complaining "
                      "of repetition. Acknowledge the correction briefly. Treat their current "
                      "statement as their report, not independently verified evidence. "
                      "Do not ask them to supply the same information again."]
            if self._correction["direct_request"]:
                guides.append("Give a direct answer to their new question, or state uncertainty. "
                              "Do not end with another question.")
        return super()._call(text, guides, report, trace)

    def turn(self, text):
        text = text.strip()
        self._correction = correction_context(text, self.history)
        context = self._correction
        try:
            reply, trace = super().turn(text)
        finally:
            self._correction = None
        if not context:
            return reply, trace
        trace["correction"] = context
        # Narrow constraint: a direct explanation request after an explicit
        # correction must receive an answer or uncertainty, not another query.
        # This is not a semantic relevance classifier.
        if context["direct_request"] and (
                "?" in reply or trace["route"] == "repair"):
            trace["rejected"].append("correction_direct_request_unanswered")
            reply = _REPAIR
            trace["route"] = "correction_repair"
        elif not context["direct_request"] and trace["route"] == "repair":
            reply = _ACK
            trace["route"] = "correction_repair"
        else:
            return reply, trace
        self.history[-1] = (text, reply)
        return reply, trace
