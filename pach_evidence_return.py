"""Opt-in explicit return to an interrupted, visitor-reported observation."""
from dataclasses import replace
import re
from time import perf_counter

from pach_habits import clauses, recognize
from pach_observation import _QUOTED, clean, reply_recall
from pach_opinions500 import OpinionBankVisit

EVIDENCE_RETURN = "hybrid-integrated-evidence-return-offline"

_RESUME = re.compile(
    r"(?:(?:now,? )?back to|to return to|let us go back to|if we may return to) "
    r"(?:the|my) (?P<subject>[a-z][a-z -]{0,48})",
    re.I,
)
# These are reversible requests about the immediate room, not disclosures,
# refusals, offers, or changes in what the visitor wants to discuss.
_DETOURS = frozenset({"seat", "set_down", "warm", "air_open", "air_shut"})


class EvidenceReturnMixin:
    """One-turn bookmark, never available for an implicit reference.

    This mixin can be tested over either the original opinion bank or a later
    compatible launcher. It does not change the bank or store world facts.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._interrupted_evidence = None

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw) > 1200:
            return super().turn(text)

        suspended, self._interrupted_evidence = self._interrupted_evidence, None
        start = perf_counter()
        pieces = clauses(raw)
        solo = len(pieces) == 1 and not _QUOTED.search(raw)
        if suspended and solo:
            named = _RESUME.fullmatch(clean(pieces[0]))
            if named:
                subject = named["subject"].casefold()
                reports = tuple(r for r in suspended.reports if r.subject == subject)
                if reports:
                    # Reorient to the named subject without pretending to have
                    # witnessed it or making one condition supersede another.
                    if len(reports) == 1:
                        line = reply_recall(reports[0])
                    else:
                        line = "There were separate observations of the " + subject + ". "
                        line += " ".join(reply_recall(r) for r in reports[-2:])
                    restored = replace(suspended, target=subject, ttl=2)
                    if suspended.target != subject:
                        # Trial count, repeated result, and pending question
                        # concern the old target, not merely this conversation.
                        restored = replace(restored, pending=None, trials=None,
                                           same=None, variation=None)
                    reply, trace = self._observation_reply(
                        raw, line, restored, {0}, pieces, "explicit_return", start
                    )
                    trace["resumed_subject"] = subject
                    return reply, trace

        thread = self.observations
        response = super().turn(text)
        move = recognize(pieces[0], None) if solo else None
        if (thread and thread.reports and not self.observations and move
                and move.key in _DETOURS and response[1].get("route") == "habit"):
            self._interrupted_evidence = thread
        return response


class EvidenceReturnVisit(EvidenceReturnMixin, OpinionBankVisit):
    """Original bank plus the opt-in observation bookmark."""
