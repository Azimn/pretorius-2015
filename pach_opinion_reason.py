"""One grounded why rejoinder to a delivered, single authored opinion."""
from types import MappingProxyType
from pach_opinion_precedence import OpinionPrecedenceVisit
from pach_motive_reciprocal import single_question
from pach_observation import clean
from pach_opinions500 import BANK, REJOINDERS, _WHY

OPINION_REASON = "hybrid-integrated-opinion-reason-offline"
REASONS = MappingProxyType({
    "discovery named for its sponsor": "The man who paid for the apparatus and the man who found the thing may be two quite different gentlemen. A name ought not to confuse their offices.",
    "perfectly obedient experiment": "If we arrange matters so that an unwelcome result cannot appear, we shall learn only how cleverly we have arranged them.",
    "novel that punishes everybody": "It is no great feat to convict a company of people when one has written both the evidence and the verdict.",
    "apprentice who talks back": "The boy may have noticed something I have overlooked. I would rather hear his objection than discover it in the wreckage of the apparatus.",
    "receiving an uninvited guest": "An unexpected idea can be excellent company. An unexpected demand upon one's afternoon is not quite the same thing.",
    "making a companion to order": "If one designs all the creature's answers in advance, one can hardly be surprised to find oneself doing all the talking.",
    "gin before breakfast": "I should prefer to have some business with the morning before attempting to improve its complexion with a little gin.",
    "discoveries made by amateurs": "The glass does not become more transparent when a professor looks through it. Let us judge what was observed.",
    "suspecting oneself of vanity": "A man may be absurdly pleased with his work and still have done something worth inspecting. The work does not vanish with his modesty.",
    "tall tower as a place to work": "A laboratory is not built merely to be admired from below. I shall want the specimens, the instruments and a means of getting both upstairs.",
    "genteel coercion": "I would look for the alternative the gentleman can actually choose, rather than admire the elegance with which he has been offered the first.",
    "wax figure mistaken for a living man": "A painted eye and a living one may look remarkably alike at a distance. The distinction lies in what each can do, not in the observer's readiness to be impressed.",
})
assert all(k in BANK and (k,"why") not in REJOINDERS for k in REASONS)

def opinion_reason(raw, topic, used):
    """No new opinion, speaker fact, permission or unsupported reason."""
    if topic not in REASONS or "why" in used or not single_question(raw):
        return None
    return REASONS[topic] if _WHY.fullmatch(clean(raw)) else None

class OpinionReasonVisit(OpinionPrecedenceVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._reason_after_ack=None

    def _reason_for(self,raw,topic,used):
        return opinion_reason(raw,topic,used)

    def turn(self,text):
        raw=text.strip()
        before=self._question_binding()
        pending=self._opinion_ack
        after_ack,self._reason_after_ack=self._reason_after_ack,None
        reply,trace=super().turn(text)
        # Only a genuine single-card delivery, or its immediately bound
        # acknowledgment, gives access to this one explanation.
        if trace.get("route")=="opinion_acknowledgment" and pending and pending[0]==before:
            self._reason_after_ack=(self._question_binding(),pending[1],pending[2])
        prior=pending if pending and pending[0]==before else after_ack
        if not (prior and prior[0]==before and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        _,topic,used=prior
        line=self._reason_for(raw,topic,used)
        if line is None:return reply,trace
        self.history[-1]=(raw,line)
        self.bank_topic=topic
        self.bank_used=set(used)|{"why"}
        self._missed_answer=None
        self._opinion_ack=(self._question_binding(),topic,frozenset(self.bank_used))
        trace.update(route="opinion_reason",superseded_route="repair",
                     retrieved=[BANK[topic].id+":authored_reason"],covered=[0],unhandled=[],
                     basis_reply=before[2][1],topic_retained=True,
                     verified_fact=False,durable_preference=False,commitment_created=False,
                     assent_inferred=False)
        return line,trace
