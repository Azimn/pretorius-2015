"""Bounded preference intent grammar for the existing authored bank."""
import re
from pach_preference_general import PreferenceGeneralVisit, BANK, ALIASES
from pach_motive_reciprocal import single_question
from pach_observation import clean

PREFERENCE_PHRASING = "hybrid-integrated-preference-phrasing-offline"
SUBJECTS = dict(ALIASES, teas="tea")
SUBJECTS.update({"book genre":"books","season of the year":"season"})
SUBJECT = "(" + "|".join(sorted(SUBJECTS,key=len,reverse=True)) + ")"
FAVORITE = re.compile(r"(?:what is your|have you a|do you have a) favou?rite (?:kind of |sort of )?"+SUBJECT,re.I)
APPEALS = re.compile(r"(?:what (?:(?:kind|sort) of )?|which )"+SUBJECT+r" (?:appeals? to you|do you favou?r)",re.I)
NAMED_DISLIKE = re.compile(r"(?:what (?:(?:kind|sort) of )?|which )"+SUBJECT+r" do you (?:dislike|avoid)",re.I)

class PreferencePhrasingVisit(PreferenceGeneralVisit):
    def turn(self,text):
        raw=text.strip()
        reply,trace=super().turn(text)
        if not (single_question(raw) and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        body=clean(raw)
        match=FAVORITE.fullmatch(body) or APPEALS.fullmatch(body)
        kind="answer"
        if not match:
            match=NAMED_DISLIKE.fullmatch(body)
            kind="dislike"
        if not match:
            return reply,trace
        subject=SUBJECTS[match[1].lower()]
        row=BANK[subject]
        line=row[kind]
        self.history[-1]=(raw,line)
        if kind=="answer":
            self._general_preference=(self._question_binding(),subject)
        trace.update(route="preference_phrasing",superseded_route="repair",
                     retrieved=["preference_bank:"+subject+":"+kind],covered=[0],
                     unhandled=[],subject=subject,answer_kind=kind,
                     answer_source="authored/dialogue/preference_bank.json",
                     origin=row["source"],verified_fact=False,commitment_created=False)
        return line,trace
