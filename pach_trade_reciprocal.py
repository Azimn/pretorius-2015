"""One adjacent reciprocal answer to a delivered trade-motive exchange."""
import re
from pach_trade_motives import TradeMotiveVisit
from pach_motive_reciprocal import single_question
from pach_observation import clean

TRADE_RECIPROCAL = "hybrid-integrated-trade-reciprocal-offline"
QUESTIONS = {
    ("bookbinding", "sewing"): (
        r"do you care how a book is bound|does the binding of a book matter to you",
        "Certainly. I object to a book which disintegrates in my hands. A fine title in gold is a poor substitute for sound sewing."),
    ("optics", "grinding"): (
        r"do you (?:ever )?use a microscope",
        "If the object is too small for the unaided eye, naturally I should consider one. Magnification without definition is merely a larger blur."),
    ("gardening", "cuttings"): (
        r"why not (?:raise|grow) them from seed",
        "Because a seedling need not resemble its parent in the particular quality one desires. If I wanted variation I should sow seed; if I wanted that plant, a cutting."),
    ("bookbinding", "spines"): (
        r"would you replace a (?:fine|good) old cover",
        "Not if it can be saved. Why discard a perfectly good piece of workmanship merely because the hinge has given way? Mend the weakness, not the appearance."),
}


class TradeReciprocalVisit(TradeMotiveVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._trade_exchange = None

    def turn(self, text):
        before = self._question_binding()
        pending, self._trade_exchange = self._trade_exchange, None
        raw = text.strip()
        reply, trace = super().turn(text)
        key = (trace.get("subject"), trace.get("answer_kind"))
        if trace.get("route") == "question_return" and key in QUESTIONS:
            self._trade_exchange = (self._question_binding(), key, trace["origin"])
        if not (pending and pending[0] == before and single_question(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        _, key, origin = pending
        pattern, line = QUESTIONS[key]
        if not re.fullmatch(pattern, clean(raw), re.I):
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="trade_reciprocal", superseded_route="repair",
                     retrieved=["trade_reciprocal:" + ":".join(key)],
                     covered=[0], unhandled=[], subject=key[0], answer_kind=key[1],
                     origin=origin, previous_turn=before[2][0], basis_reply=before[2][1],
                     answer_source="authored_opinion", verified_fact=False,
                     commitment_created=False)
        return line, trace
