"""Visit-local response to an overdue loan, without asserting ownership or return."""
import re
from pach_preference_phrasing import PreferencePhrasingVisit
from pach_observation import clean, _QUOTED

OVERDUE_LOAN = "hybrid-integrated-overdue-loan-offline"
ITEM = r"(book|volume|parcel|telescope|umbrella|atlas|dictionary|tool)"
LENDER = r"(?:the (?:bookseller|librarian)|my (?:neighbou?r|brother|sister|friend|colleague))"
OVERDUE = r"(?:i have |have )?kept it (?:longer than i (?:intended|meant to)|rather too long)"
LENT = re.compile(LENDER + r" lent me (?:a|an) (?:rather valuable )?" + ITEM + r",? and " + OVERDUE,re.I)
BORROWED = re.compile(r"i borrowed (?:a|an) " + ITEM + r" from " + LENDER + r",? and " + OVERDUE,re.I)
INTACT = re.compile(r"i have the "+ITEM+r" at home,? (?:quite )?unharmed",re.I)
APOLOGY = re.compile(r"(?:it seems to me )?an apology ought to be sufficient\. do you think otherwise\?",re.I)
RETURN_AND_APOLOGY = re.compile(r"i (?:can|shall|will) (?:return it|take it back) tomorrow\. i would rather not make (?:a great performance of apologizing|a lengthy apology)\.?",re.I)
RETURN = re.compile(r"i (?:can|shall|will) (?:return it|take it back) tomorrow",re.I)

class OverdueLoanVisit(PreferencePhrasingVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._loan_exchange=None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._loan_exchange=self._loan_exchange,None
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply) and not _QUOTED.search(raw)):
            return reply,trace
        body=clean(raw)
        origin=raw
        match=LENT.fullmatch(body) or BORROWED.fullmatch(body)
        if match and "?" not in raw:
            item,stage=match[1].lower(),"opening"
            line="Well, have you still got the thing, and is it in good order?"
        elif pending and pending[0]==prior:
            _,item,previous,origin=pending
            match=INTACT.fullmatch(body)
            if previous=="opening" and match and match[1].lower()==item and "?" not in raw:
                stage="condition"
                line="Good. Then the chief inconvenience is the delay. When can you return it?"
            elif previous=="condition" and APOLOGY.fullmatch(raw) and raw.count("?")==1:
                stage="apology"
                line="An apology is very civil. It is not a substitute for the return of the property."
            elif previous=="condition" and RETURN_AND_APOLOGY.fullmatch(raw):
                stage="intent_and_apology"
                line="Quite. The owner deserves the property, not a theatrical performance."
            elif previous=="intent_and_apology" and RETURN.fullmatch(body) and "?" not in raw:
                stage="intent"
                line="Very well. Let us leave the matter with tomorrow."
            elif previous in ("condition","apology") and RETURN.fullmatch(body) and "?" not in raw:
                stage="intent"
                line="Then let tomorrow suffice. The owner will be more interested in the thing than in a speech."
            else:
                return reply,trace
        else:
            return reply,trace
        self.history[-1]=(raw,line)
        if stage!="intent":
            self._loan_exchange=(self._question_binding(),item,stage,origin)
        trace.update(route="overdue_loan",superseded_route="repair",
                     retrieved=["overdue_loan:"+stage],covered=[0],unhandled=[],
                     subject=item,answer_kind=stage,origin=origin,
                     answer_source="visitor_statement",verified_fact=False,
                     commitment_created=False)
        return line,trace
