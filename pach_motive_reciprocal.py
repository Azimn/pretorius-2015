"""Adjacent reciprocal answers for admitted visitor motives; no biography."""
import re
from pach_material_limitation import MaterialLimitationVisit
from pach_missed_answer import single_statement
from pach_observation import clean, _QUOTED
from pach_habits import clauses

MOTIVE_RECIPROCAL = "hybrid-integrated-motive-reciprocal-offline"
QUESTIONS = {
    ("painting", "garden_colours"): (
        (r"do you paint flowers yourself", "own_practice",
         "My interest in flowers is rather more botanical than artistic. But you have chosen excellent objects for studying colour."),
        (r"how would you paint (?:flowers|a flower)", "method",
         "I should begin with a single petal and observe where its colour changes. A flower is not a daub of crimson with a stalk attached."),
    ),
    ("painting", "recommendation"): (
        (r"would you (?:take someone's|follow someone else['’]s) recommendation", "judgment",
         "I might consider a recommendation. I should certainly not allow another person's taste to relieve me of the necessity of forming my own."),
    ),
    ("printing", "hand_type"): (
        (r"do you (?:set type yourself|ever set type by hand)", "own_practice",
         "I am more concerned with the words than the composition of the type. But I appreciate a man who understands the spacing as well as the letters."),
    ),
}
FOLLOW = {
    ("painting","garden_colours","own_practice"): (r"do you think the shadows should be green", True,
        "Only if that is what you observe. A shadow may contain reflected colour; I would not prescribe green for every petal."),
    ("painting","garden_colours","method"): (r"should i copy the flower exactly", True,
        "Be exact about the thing you are studying. One carefully observed petal may tell you more than a hasty portrait of the entire flower."),
    ("painting","recommendation","judgment"): (r"i would rather choose my own subject", False,
        "Then do so. Your sister has performed her office; you need not appoint her director of the undertaking."),
    ("printing","hand_type","own_practice"): (r"i find it rather tiring", False,
        "I can well believe it. A compositor must attend to the spacing and the next letter almost at once. Speed without accuracy strikes me as a poor bargain."),
}

def single_question(raw):
    return raw.endswith("?") and raw.count("?")==1 and len(clauses(raw))==1 and not _QUOTED.search(raw)

class MotiveReciprocalVisit(MaterialLimitationVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._motive_exchange = None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._motive_exchange=self._motive_exchange,None
        raw=text.strip()
        reply,trace=super().turn(text)
        key=(trace.get("subject"),trace.get("answer_kind"))
        if trace.get("route")=="question_return" and key in QUESTIONS:
            self._motive_exchange=(self._question_binding(),key,None,trace["origin"])
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,key,kind,origin=pending
        body=clean(raw)
        if kind is None:
            if not single_question(raw):return reply,trace
            item=next(((qkind,line) for pattern,qkind,line in QUESTIONS[key]
                       if re.fullmatch(pattern,body,re.I)),None)
            if item is None:return reply,trace
            kind,line=item
            route="motive_reciprocal"
        else:
            pattern,is_question,line=FOLLOW[key+(kind,)]
            if not (single_question(raw) if is_question else single_statement(raw)):
                return reply,trace
            if not re.fullmatch(pattern,body,re.I):return reply,trace
            route="motive_followthrough"
        self.history[-1]=(raw,line)
        if route=="motive_reciprocal":
            self._motive_exchange=(self._question_binding(),key,kind,origin)
        trace.update(route=route,superseded_route="repair",
                     retrieved=[route+":"+":".join(key+(kind,))],
                     covered=[0],unhandled=[],subject=key[0],answer_kind=key[1],
                     question_kind=kind,origin=origin,previous_turn=prior[2][0],
                     basis_reply=prior[2][1],answer_source="authored_opinion",
                     verified_fact=False,commitment_created=False)
        return line,trace
