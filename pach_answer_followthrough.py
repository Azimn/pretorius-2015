"""One visit-local rejoinder to a consumed answer, bound to the actual exchange."""
import re
from dataclasses import replace
from pach_motivation import MotivationVisit
from pach_missed_answer import single_statement
from pach_observation import clean

ANSWER_FOLLOWTHROUGH = "hybrid-integrated-answer-followthrough-offline"
SCENT = ("ink_scent", r"i (?:like|enjoy|prefer) the (?:smell|scent) of (?:the |printing )?ink",
         "Ah, the smell of a printing office. A most agreeable association, provided the printing is good.")
RETURNS = {
    ("painting", "water_light"): (
        r"it changes so quickly|the light changes (?:so|very) quickly",
        "Precisely. A moment later the relations of light and shade may be quite different. You cannot paint both moments as if they were one."),
    ("printing", "proofs"): (
        r"i missed (?:one|a word) yesterday",
        "Then you have had a small demonstration of the necessity of a second reading. One's eye has an extraordinary talent for supplying what ought to be there."),
}

class AnswerFollowthroughVisit(MotivationVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._answer_return = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._answer_return = self._answer_return, None
        raw = text.strip()
        reply, trace = super().turn(text)
        slot = self._question_slot
        if slot and slot[0] == self._question_binding() and slot[1].kind == "printing":
            binding, spec, origin = slot
            if not any(a[0] == SCENT[0] for a in spec.answers):
                self._question_slot = (binding, replace(spec, answers=spec.answers + (SCENT,)), origin)
        if (trace.get("route") == "question_return" and
                (trace.get("subject"), trace.get("answer_kind")) in RETURNS):
            key = (trace["subject"], trace["answer_kind"])
            self._answer_return = (self._question_binding(), key, trace["question"], trace["origin"])
        if (pending and pending[0] == prior and single_statement(raw)
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            _, key, question, origin = pending
            pattern, line = RETURNS[key]
            if re.fullmatch(pattern, clean(raw), re.I):
                self.history[-1] = (raw, line)
                trace.update(route="answer_followthrough", superseded_route="repair",
                             retrieved=["answer_followthrough:" + ":".join(key)],
                             covered=[0], unhandled=[], subject=key[0], answer_kind=key[1],
                             question=question, origin=origin, previous_answer=prior[2][0],
                             answer_source="visitor_statement", verified_fact=False)
                return line, trace
        return reply, trace
