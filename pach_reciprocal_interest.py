"""Replies to a visitor's reciprocal question after an admitted answer.

This is a bounded authored dialogue resource, not inferred biography.
"""
import re
from pach_answer_followthrough import AnswerFollowthroughVisit
from pach_habits import clauses
from pach_observation import clean, _QUOTED

RECIPROCAL_INTEREST = "hybrid-integrated-reciprocal-interest-offline"
QUESTIONS = {
    ("painting", "water_light"): (
        ("own_practice", r"do you (?:ever paint|paint yourself)",
         "I am rather more interested in what light does than in making a picture of it. The distinction is important."),
        ("method", r"how would you paint (?:it|the light on the water)",
         "I should first decide which moment was worth preserving. Establish the relation between the light and the darker water before attending to the little ripples."),
    ),
    ("printing", "ink_scent"): (
        ("preference", r"do you (?:like|enjoy) the (?:smell|scent) of (?:the |printing )?ink",
         "Rather. Though I should prefer the scent of good ink to the sight of a badly printed page."),
    ),
    ("printing", "proofs"): (
        ("own_practice", r"do you read proofs yourself|would you read your own proofs",
         "I should certainly read the proofs of anything issued in my name. I would not leave my meaning at the mercy of a compositor."),
    ),
    ("printing", "presswork"): (
        ("knowledge", r"do you know (?:anything|much) about printing",
         "Enough to know that a handsome impression depends upon rather more than the press. Sound type and even inking are indispensable."),
    ),
}

class ReciprocalInterestVisit(AnswerFollowthroughVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._reciprocal = None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._reciprocal=self._reciprocal,None
        raw=text.strip()
        reply,trace=super().turn(text)
        key=(trace.get("subject"),trace.get("answer_kind"))
        if trace.get("route")=="question_return" and key in QUESTIONS:
            self._reciprocal=(self._question_binding(),key,trace["question"],trace["origin"])
        if (pending and pending[0]==prior and raw.endswith("?") and raw.count("?")==1
                and len(clauses(raw))==1 and not _QUOTED.search(raw)
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            _,key,question,origin=pending
            for qkind,pattern,line in QUESTIONS[key]:
                if re.fullmatch(pattern,clean(raw),re.I):
                    self.history[-1]=(raw,line)
                    trace.update(route="reciprocal_interest",superseded_route="repair",
                                 retrieved=["reciprocal_interest:"+":".join(key)+":"+qkind],
                                 covered=[0],unhandled=[],subject=key[0],answer_kind=key[1],
                                 question_kind=qkind,question=question,origin=origin,
                                 previous_answer=prior[2][0],answer_source="authored_opinion",
                                 verified_fact=False)
                    return line,trace
        return reply,trace
