"""Finite local inquiry edges, admitted only from a delivered dialogue node.

One bounded continuation slot; no inferred biography, facts, or authority.
The same route selector handles all domains instead of new code per subject.
"""
import re
from pach_trade_followthrough import TradeFollowthroughVisit
from pach_motive_reciprocal import single_question
from pach_observation import clean

TRADE_INQUIRY = "hybrid-integrated-trade-inquiry-offline"

# (subject, motive, stage) -> (question pattern, original authored reply, next stage)
EDGES = {
    ("bookbinding", "sewing", 0): (
        r"is gilt decoration important to you|does gilding matter to you|do you attach much importance to gilding",
        "To a handsome book, perhaps. To a useful one, rather less. I have seen no reason to mistake a gold leaf for a stitch.", 1),
    ("bookbinding", "sewing", 1): (
        r"would you (?:sacrifice the sewing for the decoration|give up sound sewing for gilding)",
        "Certainly not. One may admire the binding without wishing to collect its pages individually.", None),
    ("optics", "grinding", 0): (
        r"how would you test the definition(?: of a lens)?|how could you test the definition",
        "With a plate bearing fine ruled lines. Keep the illumination comparable and see which lines remain distinct. Looking impressive is not a test of an instrument.", 1),
    ("optics", "grinding", 1): (
        r"would (?:more|greater) magnification (?:settle|prove) it",
        "No. Enlarging two indistinguishable lines does not make them two distinguishable ones. One must test the detail, not merely its size.", None),
    ("gardening", "cuttings", 0): (
        r"what if (?:the cutting|a rose cutting) dies|suppose the cutting dies",
        "Then the trial has failed, not the principle. I should look at the condition of the cutting and its moisture before I blamed the rose.", 1),
    ("gardening", "cuttings", 1): (
        r"would you (?:try again|make another trial)",
        "If the rose were worth the trouble, yes. I should alter one condition and see whether the next cutting fared better. Repeating a mistake is a remarkably dull experiment.", None),
    ("bookbinding", "spines", 0): (
        r"what part would you preserve|which part of the binding would you preserve|which part would you keep",
        "The sound boards and the original tooling, if they could be retained without injuring the book. The moving joint has to be sound; I should not preserve decay merely because it is old.", 1),
    ("bookbinding", "spines", 1): (
        r"would you (?:replace|renew) the damaged joint",
        "If examination showed it could not be made sound otherwise. The remedy ought to preserve the rest, not turn an old book into a new imitation of itself.", None),
}

class TradeInquiryVisit(TradeFollowthroughVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._inquiry = None

    def turn(self,text):
        before = self._question_binding()
        pending,self._inquiry = self._inquiry,None
        raw=text.strip()
        reply,trace=super().turn(text)
        key=(trace.get("subject"),trace.get("answer_kind"),0)
        if trace.get("route")=="trade_followthrough" and key in EDGES:
            self._inquiry=(self._question_binding(),key,trace["origin"])
        if not (pending and pending[0]==before and single_question(raw)
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        _,key,origin=pending
        pattern,line,next_stage=EDGES[key]
        if not re.fullmatch(pattern,clean(raw),re.I):return reply,trace
        self.history[-1]=(raw,line)
        if next_stage is not None:
            self._inquiry=(self._question_binding(),key[:2]+(next_stage,),origin)
        trace.update(route="trade_inquiry",superseded_route="repair",
                     retrieved=["trade_inquiry:"+":".join(map(str,key))],
                     covered=[0],unhandled=[],subject=key[0],answer_kind=key[1],
                     inquiry_stage=key[2],origin=origin,previous_turn=before[2][0],
                     basis_reply=before[2][1],answer_source="authored_conditional_inquiry",
                     verified_fact=False,commitment_created=False)
        return line,trace
