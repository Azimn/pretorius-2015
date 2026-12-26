"""Conditional continuations for painting and typography, reusing graph custody.

The graph grants only authored wording to a current delivered exchange.
"""
from pach_trade_inquiry import TradeInquiryBranchesVisit
from pach_bounded_rejoinder import select_edge

ART_PRINT_INQUIRY = "hybrid-integrated-art-print-inquiry-offline"
GRAPH = {
    ("painting", "garden_colours", "method"): (
        (r"would you paint it in daylight|would you use daylight for the study",
         "I should choose a steady light, rather than chase the sun about the room. One must be able to compare the colour on the paper with the colour of the petal.", None),
        (r"would you start with a pencil|would you begin with a pencil",
         "A light pencil outline would do very well. But don't mistake the outline for the flower. Its colour and the turn of the surface are the interesting things.", None)),
    ("painting", "garden_colours", "own_practice"): (
        (r"what if the shadow appears violet|suppose the shadow looks violet",
         "Then examine the violet before deciding that it ought to be grey. The light reflected into the shadow may account for it. Nature is not obliged to use our little paint-box correctly.", None),
        (r"would you use black for every shadow|would you put black in every shadow",
         "Certainly not. A shadow need not be colourless. I should look at the colour in it rather than darken every part with the same pigment.", None)),
    ("printing", "hand_type", "own_practice"): (
        (r"would you work more slowly|would you deliberately slow down",
         "If haste were causing mistakes, yes. But a slow man can set a bad line quite as readily as a quick one. I should judge the proof.", None),
        (r"would you check the spacing first|would you examine the spacing first",
         "I would look at the line as a whole. If the gaps startle the eye, the words may be right and the composition wrong. There is a distinction worth preserving.", None)),
}

class ArtPrintInquiryVisit(TradeInquiryBranchesVisit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._art_print_node = None

    def turn(self, text):
        before = self._question_binding()
        pending, self._art_print_node = self._art_print_node, None
        raw = text.strip()
        reply, trace = super().turn(text)
        key = (trace.get("subject"), trace.get("answer_kind"), trace.get("question_kind"))
        if trace.get("route") == "motive_followthrough" and key in GRAPH:
            self._art_print_node = (self._question_binding(), key, trace["origin"])
        selected = self.select_inquiry_edge(pending, before, raw, reply, trace, self.history, GRAPH)
        if selected is None:
            return reply, trace
        key, origin, (_, line, _) = selected
        self.history[-1] = (raw, line)
        trace.update(route="art_print_inquiry", superseded_route="repair",
                     retrieved=["art_print_inquiry:" + ":".join(key)],
                     covered=[0], unhandled=[], subject=key[0], answer_kind=key[1],
                     question_kind=key[2], origin=origin, previous_turn=before[2][0],
                     basis_reply=before[2][1], answer_source="authored_conditional_inquiry",
                     verified_fact=False, commitment_created=False)
        return line, trace
