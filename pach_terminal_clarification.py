"""One immediate, character-authored clarification of a delivered terminal edge."""
import re
from pach_conditional_inquiry import ConditionalInquiryVisit
from pach_art_print_inquiry import GRAPH
from pach_motive_reciprocal import single_question
from pach_observation import clean

TERMINAL_CLARIFICATION = "hybrid-integrated-terminal-clarification-offline"
# Route, exact graph node, edge index. No new action or autobiographical claim.
CLARIFICATIONS = {
    ("art_print_inquiry",("painting","garden_colours","own_practice"),0):
        "Look at the violet on the flower, not the grey you expected to find there. The reflected light is worth examining. It is the flower that interests me, not a regulation for shadows.",
    ("trade_inquiry",("bookbinding","spines",2),0):
        "I should examine how the warped boards bear on the rest of the binding. If they are still sound, one need not discard them merely to make the book look newer.",
    ("trade_inquiry",("gardening","cuttings",2),1):
        "One change at a time. If you alter the soil and the moisture together, you have not discovered which change mattered. A rose is a poor substitute for a properly arranged trial.",
    ("art_print_inquiry",("printing","hand_type","own_practice"),0):
        "Slowness is no guarantee of good printing, my dear. Look at the proof. If the faults arose from haste, then take more time over it.",
}
_CLARIFY=re.compile(r"would you explain that again|could you put that another way",re.I)
class TerminalClarificationVisit(ConditionalInquiryVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._terminal=None
    def turn(self,text):
        before=self._question_binding()
        pending,self._terminal=self._terminal,None
        raw=text.strip()
        reply,trace=super().turn(text)
        route=trace.get("route")
        if route in ("art_print_inquiry","trade_inquiry"):
            key=(trace["subject"],trace["answer_kind"],trace["question_kind"] if route=="art_print_inquiry" else trace["inquiry_stage"])
            graph=GRAPH if route=="art_print_inquiry" else self.graph
            choices=[(i,e) for i,e in enumerate(graph.get(key,())) if e[1]==reply and e[2] is None]
            if len(choices)==1:
                i,edge=choices[0]
                if (route,key,i) in CLARIFICATIONS:
                    self._terminal=(self._question_binding(),route,key,i,edge,trace["origin"])
        if not (pending and pending[0]==before and single_question(raw)
                and trace.get("route")=="repair" and trace.get("calls")==0
                and self.history[-1]==(raw,reply)):
            return reply,trace
        _,origin_route,key,i,edge,origin=pending
        graph=GRAPH if origin_route=="art_print_inquiry" else self.graph
        if not _CLARIFY.fullmatch(clean(raw)):
            selected=self.select_inquiry_edge((before,key,origin),before,raw,reply,trace,self.history,graph)
            if not selected or selected[2]!=edge:
                # Normalizer may have annotated a different edge; don't claim
                # a match unless the selected clarification is authorized.
                trace.pop("inquiry_normalized",None)
                return reply,trace
        line=CLARIFICATIONS[(origin_route,key,i)]
        self.history[-1]=(raw,line)
        trace.update(route="terminal_clarification",superseded_route="repair",
                     retrieved=["terminal_clarification:"+":".join(map(str,key))+":"+str(i)],
                     covered=[0],unhandled=[],subject=key[0],answer_kind=key[1],
                     inquiry_edge=i,origin=origin,previous_turn=before[2][0],basis_reply=before[2][1],
                     answer_source="authored_clarification",verified_fact=False,commitment_created=False)
        return line,trace
