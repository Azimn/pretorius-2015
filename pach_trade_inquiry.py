"""Finite local inquiry edges, admitted only from a delivered dialogue node.

One bounded continuation slot; no inferred biography, facts, or authority.
The same route selector handles all domains instead of new code per subject.
"""
from pach_trade_followthrough import TradeFollowthroughVisit
from pach_bounded_rejoinder import select_edge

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
    select_inquiry_edge = staticmethod(select_edge)
    graph = {key: (edge,) for key,edge in EDGES.items()}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._inquiry = None

    def turn(self,text):
        before = self._question_binding()
        pending,self._inquiry = self._inquiry,None
        raw=text.strip()
        reply,trace=super().turn(text)
        key=(trace.get("subject"),trace.get("answer_kind"),0)
        if trace.get("route")=="trade_followthrough" and key in self.graph:
            self._inquiry=(self._question_binding(),key,trace["origin"])
        selected = self.select_inquiry_edge(pending,before,raw,reply,trace,self.history,self.graph)
        if selected is None:
            return reply,trace
        key,origin,(_,line,next_stage)=selected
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

TRADE_INQUIRY_BRANCHES = "hybrid-integrated-trade-inquiry-branches-offline"

# Original third-turn continuations, each with distinct alternatives.
# Not claims of completed experiments or personal biographical experience.
THIRD = {
    ("bookbinding","sewing",2): (
        (r"what would you look for in the sewing|what would you examine in the sewing",
         "Whether the sections are held firmly and the thread has cut into the paper. A book should open without putting every fold under unnecessary strain.", None),
        (r"would a very tight thread be better|would tighter sewing be better",
         "Not indefinitely. The paper is part of the structure, too. I should rather distribute the strain than saw through the folds with thread.", None)),
    ("optics","grinding",2): (
        (r"does illumination change the result|can the lighting change the result",
         "Decidedly. The same fine lines may be quite apparent with suitable illumination and indistinct with poor illumination. I should compare the lenses under the same conditions.", None),
        (r"would you compare two lenses on the same plate|would you use the same ruled plate",
         "Naturally. Change the glass, not the object of the test. Otherwise I have learnt less about the lenses than about my own arrangements.", None)),
    ("gardening","cuttings",2): (
        (r"which condition would you alter first|what condition would you change first",
         "That would depend on the failed cutting. If it had wilted, I should examine water loss first. I would not improve the whole garden merely to discover which part of it was at fault.", None),
        (r"would you change the soil and moisture together|would you change both conditions",
         "Not if I wished to discover the cause. Alter one, retain the other, and compare the result. The rose is not obliged to explain my muddled experiment.", None)),
    ("bookbinding","spines",2): (
        (r"what if the boards are warped|suppose the boards are warped",
         "Then I should examine how severely they distort the book. If sound enough to retain, the boards deserve consideration. One should not ruin the remaining structure in the name of straightening it.", None),
        (r"would you keep a damaged board|would you retain a damaged board",
         "If the damage were superficial and the board sound, certainly. If it no longer protects the leaves, one has a different problem. Age alone does not settle it.", None)),
}
class TradeInquiryBranchesVisit(TradeInquiryVisit):
    graph = {key: ((edge[0],edge[1],2 if key[2]==1 else edge[2]),)
             for key,edge in EDGES.items()}
    graph.update(THIRD)
