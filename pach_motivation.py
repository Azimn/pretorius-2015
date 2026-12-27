"""Visit-local answer classes for a visitor's disclosed work or hobby.

Extend only a question slot already admitted and delivered by QuestionReturnVisit.
No generic keyword matcher, personal fact write or change to the base mode.
"""
from dataclasses import replace
from pach_missed_answer import MissedAnswerVisit

MOTIVATION = "hybrid-integrated-motivation-offline"
ADDITIONAL = {
    "printing": (
        ("presswork",
         r"(?:i (?:like|prefer|enjoy) (?:working at )?(?:the )?press|"
         r"i (?:like|prefer|enjoy) (?:pulling|printing) impressions)",
         "Ah, the press. There is something very satisfying about obtaining a good impression. An indifferent one is rather less amusing."),
    ),
    "painting": (
        ("gift_of_materials",
         r"my (?:aunt|uncle|mother|father|brother|sister|friend) gave me (?:a paint box|"
         r"(?:some|a set of) (?:brushes|paints))",
         "A gift can be a very sensible beginning. It cannot be expected to paint the pictures for you."),
        ("evening_occupation",
         r"(?:because )?the evenings are long|i wanted something to do in the evenings",
         "A long evening is an excellent opportunity. I should prefer it to an evening spent doing nothing."),
        ("landscape",
         r"i (?:wanted to paint|have always liked|like painting) landscapes",
         "Ah, a landscape. It is astonishing how much of it one fails to see until one attempts to put it down."),
    ),
}

class MotivationVisit(MissedAnswerVisit):
    def turn(self, text):
        reply, trace = super().turn(text)
        pending = self._question_slot
        if pending and pending[0] == self._question_binding():
            binding, slot, origin = pending
            extra = ADDITIONAL.get(slot.kind, ())
            # A reopened question carries the same extended slot already.
            known = {answer[0] for answer in slot.answers}
            missing = tuple(answer for answer in extra if answer[0] not in known)
            if missing:
                self._question_slot = (binding, replace(slot, answers=slot.answers + missing), origin)
        return reply, trace
