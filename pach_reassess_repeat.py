"""One restatement of a delivered provisional view, never durable belief."""
import re
from types import MappingProxyType
from pach_reopened_ack import ReopenedAckVisit,acknowledgment,_ACK
from pach_conditional_revision import revision_reply
from pach_opinions500 import BANK

REASSESS_REPEAT="hybrid-integrated-reassess-repeat-offline"
_ASK=re.compile(r"(?:does that alter your opinion|would that change your view|so what is your judgment now)\?",re.I)
_LINES=MappingProxyType({
 "discovery named for its sponsor":("Credit for noticing a current is conceivable; credit for discovering it is quite another distinction.","If the needle was at fault, the explanation loses its force. I would not award the discovery on that account."),
 "perfectly obedient experiment":("The apparatus deserves some credit, if it can contradict its maker. Not a certificate of virtue.","An apparatus that records only the desired result deserves my suspicion, not my confidence."),
 "apprentice who talks back":("A prior defect would tell against laying the accident at the apprentice's door.","A sound vessel beforehand puts the accident during use in question, not the apprentice's guilt beyond question."),
 "discoveries made by amateurs":("Independent tests would be persuasive. Let us first establish that they were independent.","Agreement means rather less if the instruments were tested together."),
 "genteel coercion":("The loss of lodging would give the refusal a material consequence. Its cause is still in doubt.","Keeping his lodging would remove one objection, not acquit the patron of every pressure."),
 "tall tower as a place to work":("I would grant the hoist a successful journey, not a general recommendation.","Damage in transit would tell against the hoist; the particular cause still wants examination."),
})

def restatement(topic,kind):
    if kind in ("unresolved_inspection","incomplete_document"):
        return "My judgment? Suspended. Repetition is no substitute for an observation."
    if topic not in _LINES or kind not in ("reported_finding","reported_document_finding","reported_counterfinding"):
        return None
    return _LINES[topic][kind=="reported_counterfinding"]+" On your account, mind, not my own examination."

class ReassessRepeatVisit(ReopenedAckVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._repeat_view=None

    def _source_ok(self,pending,ack,assessment):
        report,(_,closed),topic,kind=pending
        if not self._check_report(pending) or not self._valid(assessment):return False
        if ack:
            if not (self._valid(ack) and ack[1]==report[1]+1
                    and _ACK.fullmatch(ack[2][0]) and ack[2][1]==acknowledgment(kind)):
                return False
        selected=revision_reply(assessment[2][0],topic,kind)
        return (assessment[1]==(ack or report)[1]+1 and selected is not None
                and selected[0] in ("conditional_reassessment","revision_reserved")
                and selected[1]==assessment[2][1])

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        direct=self._reassessment
        bridged=self._ack_bridge
        pending,self._repeat_view=self._repeat_view,None
        reply,trace=super().turn(text)
        mode=trace.get("revision_kind") if trace.get("route")=="reopened_reassessment" else trace.get("ack_kind") if trace.get("route")=="reopened_ack" else None
        if mode in ("conditional_reassessment","revision_reserved"):
            ack,source=(None,direct) if trace["route"]=="reopened_reassessment" else bridged or (None,None)
            assessment=self._question_binding()
            if source and self._source_ok(source,ack,assessment):
                self._repeat_view=(assessment,source,ack)
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)
                and _ASK.fullmatch(raw)):
            return reply,trace
        assessment,source,ack=pending
        if not self._source_ok(source,ack,assessment):return reply,trace
        report,(_,closed),topic,kind=source
        line=restatement(topic,kind)
        if line is None:return reply,trace
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="reassess_repeat",superseded_route="repair",topic=topic,
                     retrieved=[BANK[topic].id+":reassess_repeat"],covered=[0],unhandled=[],
                     assessment_turn=assessment[1],report_turn=report[1],closure_turn=closed[0][1],
                     finding_statement=report[2][0],finding_kind=kind,acknowledgment_turn=ack[1] if ack else None,
                     claim_source="visitor_statement",verified_fact=False,evidence_received=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,
                     assent_inferred=False,question_resolved=False)
        return line,trace
