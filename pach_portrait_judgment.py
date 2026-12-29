"""Experimental portrait conversation: report, conjecture and aesthetic judgment.

No assertion of actual likeness, motives, or having seen the object. Only the
adjacent speaker's delivered exchange can authorize a contextual rejoinder.
"""
import re
from pach_comparison_conversation import ComparisonConversationVisit
from pach_observation import _QUOTED

PORTRAIT_JUDGMENT = "hybrid-integrated-portrait-judgment-offline"
_OPEN = r"A portrait of (?:a (?:mutual acquaintance|friend|colleague)|an acquaintance) has been (?:exhibited|displayed|shown)\. (He|She) (?:says|complains(?: that)?) the (?:painter|artist) has made (him|her) look (?:much |rather )?too (old|young|severe|solemn)\."
_RESEMBLANCE = r"(?:The resemblance|The likeness) is (?:very |rather )?good(?:, as far as I can see)?[.!]?"
_MOTIVE = r"I (?:suspect|think|suppose) (he|she) (?:wanted|hoped for) a more flattering (?:version of (himself|herself)|likeness|portrait)[.!]?"
_PROMISE = r"(He|She) wanted a likeness, or so (he|she) said before the sitting[.!]?"
_SYMPATHY = r"I cannot entirely blame (him|her)\. Most of us prefer a flattering portrait\."
_UNCERTAIN = r"I(?:'m| am) not sure I can tell you more about that[.!]?"
_GOOD = r"(?:It is (?:rather )?a good painting all the same|The painting itself is (?:rather )?good)[.!]?"
_POOR = r"The painting itself is (?:rather )?poor[.!]?"
PRONOUNS={"he":("him","himself"),"she":("her","herself")}

def opening(raw):
    if _QUOTED.search(raw):
        return None
    m=re.fullmatch(_OPEN,raw,re.I)
    if m and PRONOUNS[m[1].lower()][0]==m[2].lower():
        return m[1].lower(),m[3].lower()
    return None

def portrait_move(raw, sitter, stage):
    """Return scoped move, not a finding about the sitter or the painting."""
    if _QUOTED.search(raw):
        return None
    obj, reflexive=PRONOUNS[sitter]
    if re.fullmatch(_GOOD,raw,re.I):
        return "good"
    if re.fullmatch(_POOR,raw,re.I):
        return "poor"
    if stage=="opening":
        if re.fullmatch(_RESEMBLANCE,raw,re.I):
            return "likeness"
        m=re.fullmatch(_PROMISE,raw,re.I)
        if m and m[1].lower()==m[2].lower()==sitter:
            return "promise"
    if stage in ("opening","likeness","promise"):
        m=re.fullmatch(_MOTIVE,raw,re.I)
        if m and m[1].lower()==sitter and (m[2] is None or m[2].lower()==reflexive):
            return "conjecture"
    if stage in ("opening","likeness","promise","conjecture"):
        m=re.fullmatch(_SYMPATHY,raw,re.I)
        if m and m[1].lower()==obj:
            return "sympathy"
    if stage in ("opening","likeness","promise","conjecture","sympathy") and re.fullmatch(_UNCERTAIN,raw,re.I):
        return "uncertain"
    return None

LINES={
    "opening":"One complains of the painter when one's quarrel may be with the mirror. Did you think it a good likeness?",
    "likeness":"Then the painter may have succeeded rather better than the sitter wished.",
    "promise":"A likeness and a compliment are not quite the same commission.",
    "conjecture":"Quite possibly. There is a remarkable difference between wishing to be flattered and proving that the painter has been unjust.",
    "sympathy":"Oh, vanity is perfectly comprehensible. I should not make it a rule of composition.",
    "uncertain":"Then let us leave the gentleman's vanity an open question.",
    "good":"Precisely. I should judge a painting by rather more than the gratification of its subject.",
    "poor":"Then that is a separate criticism. The sitter's displeasure proves neither the merit nor the poverty of the work.",
}

class PortraitJudgmentVisit(ComparisonConversationVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._portrait_exchange=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._portrait_exchange=self._portrait_exchange,None
        raw=text.strip().replace("’","'")
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(text.strip(),reply)):
            return reply,trace
        start=opening(raw)
        if start:
            sitter,complaint=start
            stage="opening"
            origin=text.strip()
        elif pending and pending[0]==prior:
            _,sitter,complaint,last,origin=pending
            stage=portrait_move(raw,sitter,last)
        else:
            return reply,trace
        if stage is None:
            return reply,trace
        line=LINES[stage]
        if stage=="uncertain" and sitter=="she":
            line="Then let us leave the lady's vanity an open question."
        self.history[-1]=(text.strip(),line)
        if stage not in ("good","poor"):
            self._portrait_exchange=(self._question_binding(),sitter,complaint,stage,origin)
        trace.update(route="portrait_judgment_"+stage,superseded_route="repair",
                     retrieved=["portrait_judgment:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,
                     sitter=sitter,reported_complaint=complaint,verified_fact=False,
                     motive_confirmed=False,seen_painting=False,commitment_created=False,
                     physical_action=False)
        return line,trace
