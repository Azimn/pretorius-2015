"""An opt-in, short-lived assessment of a visitor's practical proposal."""
import re

from pach_habits import clauses
from pach_observation import _QUOTED, clean
from pach_acoustic_correction import AcousticCorrectionVisit

ORDINARY_PROPOSAL = "hybrid-integrated-ordinary-proposal-offline"


def _rule(pattern):
    return re.compile(pattern, re.I).fullmatch


_INTRO = _rule(
    r"i (?:baked|made|tried (?:making|baking)) (?:a loaf(?: of bread)?|bread)"
    r"(?: yesterday| today| this morning| last night)?"
)
_UNBAKED = r"(?:raw|dough(?:y)?)"
_ANAPHORIC_RESULT = _rule(
    rf"(?:the crust (?:looked excellent|was (?:brown|dark)) but )?the (?:middle|cent(?:re|er)) "
    rf"was (?:still )?{_UNBAKED}(?: when i cut it)?"
)
_NAMED_RESULT = _rule(
    rf"(?:the|my) (?:bread|loaf) was (?:brown|dark) (?:on the )?outside "
    rf"but (?:the|its) (?:middle|cent(?:re|er)) was (?:still )?{_UNBAKED}"
)
_COOLER = r"(?:a cooler oven|a less fierce oven|lowering (?:the heat|the oven temperature))"
_PROPOSAL = _rule(
    rf"(?:(?:my neighbou?r|i) suggested|i wondered about|i thought of) {_COOLER}"
)
_ELLIPSIS = _rule(
    r"(?:would (?:that|it) make sense(?: to you)?|is (?:that|it) worth trying|would that help)"
)
_DIRECT = _rule(
    rf"(?:would|could) {_COOLER} help (?:this|the|my) (?:bread|loaf) (?:bake|cook) through"
)


class OrdinaryProposalVisit(AcousticCorrectionVisit):
    """Take up a proposal only inside the visitor's current example."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._baking = None
        self._baking_result = None
        self._baking_proposal = None

    def turn(self, text):
        intro, self._baking = self._baking, None
        result, self._baking_result = self._baking_result, None
        proposal, self._baking_proposal = self._baking_proposal, None
        raw = text.strip()
        reply, trace = super().turn(text)
        if (not raw or len(raw) > 1200 or _QUOTED.search(raw)
                or len(clauses(raw)) != 1):
            return reply, trace

        body = clean(self._recognition_text(raw))
        if not raw.endswith("?"):
            if _INTRO(body):
                self._baking = raw
            elif _NAMED_RESULT(body) or (intro and _ANAPHORIC_RESULT(body)):
                self._baking_result = raw
            elif result and _PROPOSAL(body):
                self._baking_proposal = (result, raw)
            return reply, trace

        if (trace.get("route") != "repair" or trace.get("calls") != 0
                or not self.history or self.history[-1] != (raw, reply)):
            return reply, trace

        if proposal and _ELLIPSIS(body):
            observation, proposed_change = proposal
        elif _DIRECT(body) and (result or proposal):
            observation = result or proposal[0]
            proposed_change = raw
        else:
            return reply, trace

        # Period source: Beeton (1861), ch. XXXIV, oven heat should
        # penetrate dough without hardening the outside. The record supplies
        # no proof of cause, cook time or temperature for this particular loaf.
        line = ("It might, if the crust set before the heat reached the middle. "
                "A handsome crust is an excellent alibi. Try the same-sized loaf "
                "with a less fierce oven, and judge it by the middle this time.")
        self.history[-1] = (raw, line)
        trace.update(route="ordinary_proposal", retrieved=["knowledge:beeton-1861-bread"],
                     superseded_route="repair", covered=[0], unhandled=[],
                     reason="matched current baking observation and practical proposal",
                     proposal_source="visitor", observation=observation,
                     proposed_change=proposed_change, cause_confirmed=False)
        return line, trace


VOCATIVE = "hybrid-integrated-vocative-recognition-offline"
_DIRECT_ADDRESS = re.compile(r"(?P<body>[^,.!?\r\n]+), Doctor(?P<end>[.!?])", re.I)


class VocativeVisit(OrdinaryProposalVisit):
    """Expose a narrow match view; never replace the submitted utterance."""

    def _recognition_text(self, raw):
        if _QUOTED.search(raw) or any(q in raw for q in ('"', '‘', '’', '“', '”')):
            return raw
        match = _DIRECT_ADDRESS.fullmatch(raw)
        if not match or not match["body"].strip():
            return raw
        return match["body"] + match["end"]
