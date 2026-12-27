"""Expand actual delivered QuestionReturn slots for additional occupations.

Reuse the existing answer/recovery mechanism; no independent biography or
new world facts. The visitor's testimony stays visit-local.
"""
import re
from pach_motive_reciprocal import MotiveReciprocalVisit
from pach_question_return import QuestionSlot
from pach_missed_answer import single_statement
from pach_observation import clean

TRADE_MOTIVES = "hybrid-integrated-trade-motives-offline"
SEW=("sewing",r"(?:i (?:like|enjoy) )?sewing the sections",
     "Quite. A binding may look very grand on the shelf, but it is the sewing that must keep the book together.")
SPINES=("spines",r"(?:i (?:like|enjoy) )?repairing damaged spines",
        "A worthy occupation. I should rather have a sound old book than a magnificent new cover concealing a broken one.")
SLOTS=(
    QuestionSlot("bookbinding",r"i (?:am|work as) a bookbinder",
        "What part of the work do you like best?","occupation",(SEW,SPINES)),
    QuestionSlot("bookbinding",r"i (?:have taken up|took up|have taken to|spend my evenings) (?:binding books|bookbinding)",
        "What drew you to it in the first place?","hobby",(SEW,SPINES)),
    QuestionSlot("optics",r"i (?:am|work as) an optician",
        "What part of the work do you like best?","occupation",(
        ("grinding",r"(?:i (?:like|enjoy) )?grinding lenses",
         "A decidedly exacting occupation. One cannot persuade a badly figured lens to improve the image by looking at it more earnestly."),)),
    QuestionSlot("gardening",r"i (?:have taken up|took up|have taken to|spend my evenings) gardening",
        "What drew you to it in the first place?","hobby",(
        ("cuttings",r"i wanted to (?:raise|grow) plants from cuttings",
         "An excellent way of retaining the qualities of a particular plant. The small business of persuading it to make roots is rather interesting in itself."),)),
)

class TradeMotiveVisit(MotiveReciprocalVisit):
    def turn(self,text):
        raw=text.strip()
        reply,trace=super().turn(text)
        if (self._question_slot is None and single_statement(raw)
                and self.history[-1]==(raw,reply) and trace.get("route")=="habit"):
            for slot in SLOTS:
                if (reply==slot.question and trace.get("retrieved")==["habit:"+slot.habit]
                        and re.fullmatch(slot.origin,clean(raw),re.I)):
                    self._question_slot=(self._question_binding(),slot,raw)
                    break
        return reply,trace
