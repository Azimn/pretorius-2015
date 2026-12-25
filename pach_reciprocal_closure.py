"""Bounded closure of a reciprocal exchange; agreement does not establish truth."""
import re
from pach_reciprocal_interest import ReciprocalInterestVisit
from pach_missed_answer import single_statement
from pach_observation import clean

RECIPROCAL_CLOSURE = "hybrid-integrated-reciprocal-closure-offline"
AGREE = r"(?:then )?we agree on that|i (?:quite )?agree(?: with you)?|that makes sense|i see your point"
DISAGREE = r"i (?:do not|don't) agree(?: with you)?|i disagree(?: with you)?"
INTENT = r"i (?:shall|will) try that(?: next time)?"
DECLINE = r"i (?:shall|will) not try that"
AGREEMENT_LINES = {
    "method": "Good. The next picture will be a better argument than either of us.",
    "own_practice": "Then there is no occasion to argue about it.",
    "preference": "A pleasant instance of agreement. We needn't make a doctrine of it.",
    "knowledge": "Quite. It is the impression one must judge, not the magnificence of the machinery.",
}
DISAGREEMENT_LINES = {
    "method": "Then try your own method. The subject will be a better judge than either of us.",
    "own_practice": "You are at liberty to disagree. I cannot give you a different opinion merely for company's sake.",
    "preference": "Well, tastes do differ. I see no necessity for arranging mine to suit yours.",
    "knowledge": "By all means disagree. It does not dispose of the reasons I gave you.",
}

class ReciprocalClosureVisit(ReciprocalInterestVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._closure=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._closure=self._closure,None
        raw=text.strip()
        reply,trace=super().turn(text)
        if trace.get("route")=="reciprocal_interest":
            self._closure=(self._question_binding(),trace["subject"],trace["answer_kind"],trace["question_kind"])
        if (pending and pending[0]==prior and single_statement(raw)
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            _,subject,answer,qkind=pending
            body=clean(raw)
            if re.fullmatch(AGREE,body,re.I):
                stance,line="agreement",AGREEMENT_LINES[qkind]
            elif re.fullmatch(DISAGREE,body,re.I):
                stance,line="disagreement",DISAGREEMENT_LINES[qkind]
            elif qkind=="method" and re.fullmatch(INTENT,body,re.I):
                stance,line="stated_intent","Try it if you please. I should judge the result rather than the promise."
            elif qkind=="method" and re.fullmatch(DECLINE,body,re.I):
                stance,line="declines_method","By all means leave it. I proposed a method, not an obligation."
            else:
                return reply,trace
            self.history[-1]=(raw,line)
            trace.update(route="reciprocal_closure",superseded_route="repair",
                         retrieved=["reciprocal_closure:"+qkind+":"+stance],
                         covered=[0],unhandled=[],subject=subject,answer_kind=answer,
                         question_kind=qkind,stance=stance,previous_question=prior[2][0],
                         basis_reply=prior[2][1],answer_source="visitor_statement",
                         verified_fact=False,commitment_created=False)
            return line,trace
        return reply,trace
