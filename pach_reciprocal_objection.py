"""One reasoned response to an actual reciprocal answer, without belief writes."""
import re
from pach_reciprocal_closure import ReciprocalClosureVisit
from pach_habits import clauses
from pach_observation import clean, _QUOTED

RECIPROCAL_OBJECTION = "hybrid-integrated-reciprocal-objection-offline"
# Each route is bound to a delivered answer, not merely a topic word.
REASONS = {
    ("painting", "water_light", "method"): (
        ("preference", "question", r"(?:but )?what if i (?:prefer (?:painting )?the clouds|would rather paint the sky)",
         "Then make the sky your subject. I have no objection to clouds, provided the picture has some intelligible relation to the light."),
        ("preference", "statement", r"(?:but )?i prefer painting the clouds",
         "Then give the clouds precedence. The water may be obliged to take a subordinate part."),
        ("method_limitation", "statement", r"(?:but )?the light changes too quickly",
         "Precisely why I suggested choosing a moment. A picture need not be a record of every change in the weather."),
    ),
    ("printing", "proofs", "own_practice"): (
        ("reason", "statement", r"(?:but )?an author can (?:miss his own mistakes|overlook his own errors)",
         "Certainly. An author knows what he intended to write. A second reader may discover what he actually wrote."),
        ("reported_result", "statement", r"i missed a word in my own proof yesterday",
         "If you missed it, another reader might have saved you the trouble. I see no virtue in dispensing with a second pair of eyes."),
    ),
    ("printing", "presswork", "knowledge"): (
        ("reason", "statement", r"(?:but )?even inking cannot mend worn type",
         "Of course not. I said sound type as well as even inking. One virtue cannot be expected to perform the duties of the other."),
        ("reason", "statement", r"(?:but )?good type cannot make up for uneven inking",
         "Quite. Good type is a necessary condition, not an excuse for careless inking."),
    ),
    ("printing", "ink_scent", "preference"): (
        ("reason", "statement", r"(?:but )?the smell tells you nothing about the impression",
         "Naturally. I expressed a preference for the scent, not a method of examining the impression."),
    ),
}

class ReciprocalObjectionVisit(ReciprocalClosureVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._reciprocal_objection = None

    def turn(self, text):
        prior = self._question_binding()
        pending, self._reciprocal_objection = self._reciprocal_objection, None
        raw = text.strip()
        reply, trace = super().turn(text)
        key = (trace.get("subject"), trace.get("answer_kind"), trace.get("question_kind"))
        if trace.get("route") == "reciprocal_interest" and key in REASONS:
            self._reciprocal_objection = (self._question_binding(), key)
        if (pending and pending[0] == prior and len(clauses(raw)) == 1
                and not _QUOTED.search(raw) and raw.count("?") <= 1
                and trace.get("route") == "repair" and trace.get("calls") == 0
                and self.history[-1] == (raw, reply)):
            _, key = pending
            form = "question" if raw.endswith("?") else "statement"
            for kind, expected_form, pattern, line in REASONS[key]:
                if expected_form == form and re.fullmatch(pattern, clean(raw), re.I):
                    self.history[-1] = (raw, line)
                    trace.update(route="reciprocal_objection", superseded_route="repair",
                                 retrieved=["reciprocal_objection:"+":".join(key)+":"+kind],
                                 covered=[0], unhandled=[], subject=key[0],
                                 answer_kind=key[1], question_kind=key[2],
                                 objection_kind=kind, previous_question=prior[2][0],
                                 basis_reply=prior[2][1], visitor_report=raw if kind=="reported_result" else None,
                                 answer_source="visitor_statement" if form=="statement" else "visitor_question",
                                 verified_fact=False, commitment_created=False)
                    return line, trace
        return reply, trace
