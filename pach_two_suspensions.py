"""Opt-in return to an earlier of two separately acknowledged open inquiries.

Only exact actor-local delivered receipts. Independent of persistence or facts.
"""
from pach_habit_release_custody import HabitReleaseCustodyVisit
from pach_testimony_reentry import return_topic,_REL,_BASIS
from pach_two_axis_testimony import _VERIFY
from pach_opinions500 import BANK

TWO_SUSPENSIONS="hybrid-integrated-two-suspensions-offline"
# These paths have already handled their own source-bound admission.
_CHAIN_ROUTES=frozenset(("opinion500","opinion_reason","opinion_challenge",
 "challenge_evidence","counterexample","claim_source","claim_detail","detail_judgment",
 "evidence_detail","inspection_followup","conditional_revision","unresolved_return",
 "reopened_reassessment","competing_report","competing_choice","source_relationship",
 "dispute_basis","two_axis_testimony","axis_correction","axis_correction_verification",
 "two_axis_verification"))
_MAX_SPAN=32
_FLAGS=dict(verified_fact=False,evidence_received=False,independence_verified=False,
 opinion_changed=False,world_state_changed=False,commitment_created=False,
 question_resolved=False,assent_inferred=False)

class TwoSuspensionsVisit(HabitReleaseCustodyVisit):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self._earlier=None
        self._earlier_return=None

    def _valid_suspension(self,pending):
        close,slot,r,b,chain,gaps=pending
        return (self._valid(close) and all(self._valid(x) for x in chain+gaps)
                and self._release_chain(slot,close)==(r,b,chain))

    def _valid_span(self,record):
        first,span,second=record
        if not self._valid_suspension(first):return False
        close=first[0]
        if len(span)>_MAX_SPAN or any(x[1]!=close[1]+i+1 or not self._valid(x)
                                     for i,x in enumerate(span)):return False
        if second is None:return True
        return (self._valid_suspension(second) and first[1][2]!=second[1][2]
                and second[0] in span and second[1][1][0][1]>close[1])

    def turn(self,text):
        raw=text.strip();prior=self._question_binding()
        earlier,self._earlier=self._earlier,None
        returned,self._earlier_return=self._earlier_return,None
        if earlier and not self._valid_span(earlier):earlier=None
        reply,trace=super().turn(text)
        route=trace.get("route")
        receipt=self._question_binding()
        # Require exact actual reply, no residual generation or unhandled clauses.
        valid_turn=(trace.get("calls")==0 and not trace.get("unhandled")
                    and self.history[-1]==(raw,reply))
        new_release=route=="testimony_release" or trace.get("testimony_release_custody")
        if new_release and valid_turn and self._suspended_testimony:
            pending=self._suspended_testimony
            if not self._valid_suspension(pending):return reply,trace
            if earlier and earlier[2] is None:
                first,span,_=earlier
                record=(first,span+(receipt,),pending)
                if self._valid_span(record):
                    self._earlier=record
                    return reply,trace
            self._earlier=(pending,(),None)
            return reply,trace
        if returned and valid_turn and route=="repair" and _VERIFY.fullmatch(raw):
            old,answer=returned
            if prior==answer and self._valid(answer) and self._valid_span(old):
                topic=old[0][1][2]
                line="No. We have returned to the earlier testimony, not established its truth."
                self.history[-1]=(raw,line);self._missed_answer=None
                trace.update(route="earlier_testimony_status",superseded_route="repair",
                    topic=topic,retrieved=[BANK[topic].id+":earlier_testimony_status"],
                    covered=[0],unhandled=[],reentry_turn=answer[1],**_FLAGS)
                return line,trace
        if not earlier:return reply,trace
        first,span,second=earlier
        topic=first[1][2]
        if (second and valid_turn and route=="repair" and self._return_topic(raw)==topic
                and span and prior==span[-1]):
            _,_,r,b,_,_=first
            line="Ah, the earlier question. "+_REL[r]+" "+_BASIS[b]+" Neither account has been established."
            self.history[-1]=(raw,line);self._missed_answer=None
            self._suspended_testimony=None
            self._earlier_return=(earlier,self._question_binding())
            trace.update(route="earlier_testimony_reentry",superseded_route="repair",topic=topic,
                retrieved=[BANK[topic].id+":earlier_testimony_reentry"],covered=[0],unhandled=[],
                earlier_release_turn=first[0][1],later_release_turn=second[0][1],
                source_relation=r,dispute_basis=b,claim_source="visitor_statement",**_FLAGS)
            return line,trace
        # A separately handled chain may intervene, but any repair, reentry,
        # unhandled clause or topic mismatch erases the earlier receipt.
        if not valid_turn:return reply,trace
        if second:
            allowed=route=="opinion500" and self.bank_topic not in (topic,second[1][2])
        else:
            allowed=route in _CHAIN_ROUTES and trace.get("topic")!=topic
            if not span:
                allowed=allowed and route=="opinion500" and self.bank_topic!=topic
        if allowed:
            record=(first,span+(receipt,),second)
            if self._valid_span(record):self._earlier=record
        return reply,trace
