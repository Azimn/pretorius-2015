"""Bound adjacent replies to an actually delivered trade exchange; not a fact store."""
import re
from pach_trade_reciprocal import TradeReciprocalVisit
from pach_motive_reciprocal import single_question
from pach_observation import clean

TRADE_FOLLOWTHROUGH = "hybrid-integrated-trade-followthrough-offline"
ANSWERS = {
    ("bookbinding", "sewing"): (
        r"would you (?:choose|prefer) leather or cloth|which would you choose,? leather or cloth",
        "Leather, perhaps, for a book worth the expense. For an ordinary working volume I should choose sound cloth over inferior leather. I have no ambition to pay for appearances."),
    ("optics", "grinding"): (
        r"what makes a lens (?:give|produce) a clear image|why does a well made lens give a clear image",
        "The rays from each point of the object must meet at the corresponding point of the image. Get the shape or the focus wrong and you have a blur. Rather a waste of good glass."),
    ("gardening", "cuttings"): (
        r"would you (?:try|attempt) (?:taking )?cuttings from a rose|would you try rose cuttings",
        "Certainly, if there were a particular rose I wished to perpetuate. A cutting is a sensible experiment, not a guarantee of roots. I should be interested to see the result."),
    ("bookbinding", "spines"): (
        r"what if the leather is brittle|what if the old leather has become brittle",
        "Then I should be rather less enthusiastic about retaining it at a moving joint. I would examine the damage before deciding what could be saved. No amount of gilding will make a brittle skin flexible."),
}


class TradeFollowthroughVisit(TradeReciprocalVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._follow_trade = None

    def turn(self, text):
        before = self._question_binding()
        pending, self._follow_trade = self._follow_trade, None
        raw = text.strip()
        reply, trace = super().turn(text)
        key = (trace.get("subject"), trace.get("answer_kind"))
        if trace.get("route") == "trade_reciprocal" and key in ANSWERS:
            self._follow_trade = (self._question_binding(), key, trace["origin"])
        if not (pending and pending[0] == before and single_question(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            return reply, trace
        _, key, origin = pending
        pattern, line = ANSWERS[key]
        if not re.fullmatch(pattern, clean(raw), re.I):
            return reply, trace
        self.history[-1] = (raw, line)
        trace.update(route="trade_followthrough", superseded_route="repair",
                     retrieved=["trade_followthrough:" + ":".join(key)],
                     covered=[0], unhandled=[], subject=key[0], answer_kind=key[1],
                     origin=origin, previous_turn=before[2][0], basis_reply=before[2][1],
                     answer_source="authored_conditional_explanation", verified_fact=False,
                     commitment_created=False)
        return line, trace
