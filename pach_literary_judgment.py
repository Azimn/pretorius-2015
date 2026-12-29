"""Opt-in literary conversation distinguishing story, reader opinion and author intent."""
import re
from pach_portrait_judgment import PortraitJudgmentVisit
from pach_observation import _QUOTED

LITERARY_JUDGMENT = "hybrid-integrated-literary-judgment-offline"
_OPEN = r"I (?:finished|read|have just read|have just finished) a (?:novel|story|book) in which the (least admirable|least respectable|most admirable|most respectable) character was the only one who acted (decently|honourably|honorably|dishonourably|dishonorably|badly) (?:at the end|in the final chapter)[.!]?"
_END = r"The ending (?:struck me as|seemed to me) (less|more) interesting than the rest of the (?:book|novel|story)[.!]?"
_RETURN = r"(He|She) returned (?:something valuable|a valuable object) that the respectable hero had quietly taken[.!]?"
_PUNISH = r"The author nevertheless punished (him|her) in the final chapter and rewarded the hero[.!]?"
_INTENT = r"I (?:wonder|suspect|think) (?:if|whether|that) the (?:author|writer) was afraid that (?:the )?readers would approve of the wrong person[.!]?"
_CLOSE = r"I (?:shall|will) look for a (?:better|different) book[.!]?"
_UNCERTAIN = r"I(?:'m| am) not sure I can tell you more about that[.!]?"

def literary_opening(raw):
    if _QUOTED.search(raw):
        return None
    m=re.fullmatch(_OPEN,raw,re.I)
    if not m:
        return None
    less=m[1].lower().startswith("least")
    decent=m[2].lower() in ("decently","honourably","honorably")
    if less==decent:
        return "unlikely_virtue" if less else "respectable_fault"
    return None

def literary_move(raw, direction, stage, actor=None):
    """Return (move, referent), never a verified proposition."""
    if _QUOTED.search(raw):
        return None
    if re.fullmatch(_CLOSE,raw,re.I):
        return "close",actor
    if stage=="opening" and direction=="unlikely_virtue":
        m=re.fullmatch(_RETURN,raw,re.I)
        if m:
            return "reported_action",m[1].lower()
    if stage=="reported_action":
        m=re.fullmatch(_PUNISH,raw,re.I)
        if m and m[1].lower()=={"he":"him","she":"her"}.get(actor):
            return "reported_outcome",actor
    if stage in ("opening","reported_action","reported_outcome"):
        m=re.fullmatch(_END,raw,re.I)
        if m:
            return "reader_"+m[1].lower(),actor
    if stage in ("opening","reported_action","reported_outcome","reader_less","reader_more") and re.fullmatch(_INTENT,raw,re.I):
        return "conjecture",actor
    if stage in ("opening","reported_action","reported_outcome","reader_less","reader_more","conjecture") and re.fullmatch(_UNCERTAIN,raw,re.I):
        return "uncertain",actor
    return None

LINES={
    "unlikely_virtue":"An agreeable reversal. Respectability is not a guarantee of virtue. What did this remarkable character do?",
    "respectable_fault":"Very interesting. A respectable appearance may conceal a most unrespectable disposition. What did the character do?",
    "reported_action":"Then the person who took it seems to have enjoyed a better reputation than the person who put the matter right. That is the interesting part.",
    "reported_outcome":"How convenient for the respectable hero. I should like a novelist to have the courage of his own characters.",
    "reader_less":"A conclusion need not be a moral lecture. I should prefer one that follows from the characters rather than from the author's desire to put them in order.",
    "reader_more":"Then the inequality between reputation and conduct may have been worth making visible. I find that a rather better subject than a parade of virtuous people.",
    "conjecture":"It is possible. But the ending tells us how the author disposed of his characters, not what he privately feared.",
    "uncertain":"Very well. We needn't invent an explanation for the author.",
    "close":"By all means. One novel is quite enough of an acquaintance for an evening.",
}

class LiteraryJudgmentVisit(PortraitJudgmentVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._literary_exchange=None

    def turn(self,text):
        prior=self._question_binding()
        pending,self._literary_exchange=self._literary_exchange,None
        raw=text.strip().replace("’","'")
        reply,trace=super().turn(text)
        if not (trace.get("route")=="repair" and trace.get("calls")==0 and self.history[-1]==(text.strip(),reply)):
            return reply,trace
        direction=literary_opening(raw)
        if direction:
            origin=text.strip()
            stage="opening"
            actor=None
            line=LINES[direction]
        elif pending and pending[0]==prior:
            _,direction,last,actor,origin=pending
            selected=literary_move(raw,direction,last,actor)
            if selected is None:
                return reply,trace
            stage,actor=selected
            line=LINES[stage]
        else:
            return reply,trace
        self.history[-1]=(text.strip(),line)
        if stage!="close":
            self._literary_exchange=(self._question_binding(),direction,stage,actor,origin)
        trace.update(route="literary_judgment_"+stage,superseded_route="repair",
                     retrieved=["literary_judgment:"+stage],covered=[0],unhandled=[],
                     answer_source="authored_conversation",origin=origin,
                     moral_contrast=direction,reported_actor=actor,verified_fact=False,
                     author_intent_confirmed=False,read_book=False,commitment_created=False,
                     physical_action=False)
        return line,trace
