"""Answer consumption for explicitly delivered social questions.

The visitor's account is a public conversational statement, not a verified
fact or a persistent change to the Doctor's own interests.
"""
from dataclasses import dataclass
import re

from pach_habits import clauses
from pach_observation import clean, _QUOTED
from pach_label_evidence import LabelEvidenceVisit

QUESTION_RETURN = "hybrid-integrated-question-return-offline"

@dataclass(frozen=True)
class QuestionSlot:
    kind: str
    origin: str
    question: str
    habit: str
    answers: tuple[tuple[str, str, str], ...]

SLOTS = (
    QuestionSlot("printing", r"i (?:am|work as) a (?:printer|typesetter)",
                 "What part of the work do you like best?", "occupation", (
        ("hand_type", r"(?:i (?:like|enjoy) )?setting (?:the )?type by hand",
         "Ah, the little letters must behave themselves before the book can. There is a satisfaction in that."),
        ("proofs", r"(?:i (?:like|enjoy) )?(?:reading|correcting) (?:the )?proofs",
         "A very necessary occupation. The finest sentence in the world is not improved by a missing word."),
        ("wages", r"i like the wages",
         "An excellent reason for staying at work. Not necessarily a reason for liking it."),
    )),
    QuestionSlot("painting", r"i (?:have taken up|took up|have taken to|spend my evenings) painting",
                 "What drew you to it in the first place?", "hobby", (
        ("garden_colours", r"i liked the colou?rs in the garden|the colou?rs of the flowers drew me to it",
         "A flower has a most inconvenient way of refusing to be just one colour. I can quite see the attraction."),
        ("water_light", r"i wanted to paint the light on the water",
         "A particularly elusive subject. The light will have changed before you've persuaded it to sit still."),
        ("recommendation", r"my sister recommended it",
         "A recommendation will get you as far as the first picture. One hopes the second is your own affair."),
    )),
)

class QuestionReturnVisit(LabelEvidenceVisit):
    """Consume one adjacent answer only to the question actually delivered."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._question_slot = None

    def _question_binding(self):
        return self.visitor, len(self.history), self.history[-1] if self.history else None

    def turn(self, text):
        pending, self._question_slot = self._question_slot, None
        prior = self._question_binding()
        raw = text.strip()
        reply, trace = super().turn(text)
        single = (len(clauses(raw)) == 1 and not _QUOTED.search(raw)
                  and not raw.endswith("?") and self.history[-1] == (raw, reply))
        body = clean(raw)
        if single and trace.get("route") == "habit":
            for slot in SLOTS:
                if (reply == slot.question and trace.get("retrieved") == ["habit:" + slot.habit]
                        and re.fullmatch(slot.origin, body, re.I)):
                    self._question_slot = (self._question_binding(), slot, raw)
                    break
        if not (pending and pending[0] == prior and single
                and trace.get("route") == "repair" and trace.get("calls") == 0):
            return reply, trace
        _, slot, origin = pending
        for answer_kind, pattern, line in slot.answers:
            if re.fullmatch(pattern, body, re.I):
                self.history[-1] = (raw, line)
                trace.update(route="question_return", superseded_route="repair",
                             retrieved=["habit:" + slot.habit + ":" + answer_kind],
                             covered=[0], unhandled=[], question=slot.question,
                             origin=origin, answer_kind=answer_kind, subject=slot.kind,
                             answer_source="visitor_statement", verified_fact=False)
                return line, trace
        return reply, trace
