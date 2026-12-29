"""Return to an explicitly suspended actor-local inquiry; never validate testimony."""
import re
from pach_testimony_release import TestimonyReleaseVisit,is_release
from pach_axis_correction import parse_correction
from pach_two_axis_testimony import paired,_VERIFY
from pach_opinions500 import BANK,topic_key

TESTIMONY_REENTRY="hybrid-integrated-testimony-reentry-offline"
_RETURN=re.compile(r"(?:may we return to (?:the question of|the accounts concerning) ([a-z ]+)\?|i should like to (?:return to the question of|revisit the testimony about) ([a-z ]+)\.)",re.I)
_RELEASE_LINE="Very well. We need not settle it today. A question can remain open without occupying the entire evening."
_REL={
 "reported_dependent":"If they came from one source, two accounts are no substitute for a second observation.",
 "reported_separate":"If the witnesses observed independently, I should compare their circumstances.",
 "reported_unknown":"We had not established whether the witnesses observed independently.",
}
_BASIS={
 "reported_interpretation":"We were concerned with their explanations of the observation.",
 "reported_observation":"We must first settle what each actually observed.",
 "reported_unknown":"We still have to distinguish what they saw from what they made of it.",
}
def return_topic(raw):
    if len(raw)>160:return None
    m=_RETURN.fullmatch(raw)
    if not m:return None
    k=topic_key(m[1] or m[2])
    return k if k in BANK else None

class TestimonyReentryVisit(TestimonyReleaseVisit):
    """One live conversational receipt, no persistent fact or world mutation."""
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self._suspended_testimony=None

    def _return_topic(self,raw):
        return return_topic(raw)

    def _valid_release_reply(self,receipt):
        return receipt[2][1]==_RELEASE_LINE

    def _release_chain(self,slot,receipt):
        prior,pair,topic=slot
        if not(self._valid_pair(pair) and self._valid(prior) and self._valid(receipt)
               and prior[1]+1==receipt[1] and is_release(receipt[2][0])
               and self._valid_release_reply(receipt)):return None
        _,_,choice,r,b,_=pair
        # Verify exact original inquiry topic; no authority from a loose receipt label.
        _,record=choice
        origin=record[1]
        if topic!=origin[4][1][2]:return None
        chain=[]
        correction=False;verified=False
        for i in range(pair[0][1]+1,receipt[1]):
            q,a=self.history[i-1]
            parsed=parse_correction(q)
            if parsed and not correction and not verified:
                axis,value=parsed
                r,b=(value,b) if axis=="relation" else (r,value)
                if a!="Very well, let us amend that distinction. "+paired(r,b):return None
                correction=True
            elif _VERIFY.fullmatch(q) and not verified:
                line=("No. Your correction alters the inquiry, not the evidence in our hands." if correction
                      else "No. We have two distinctions to guide an inquiry, not an established result.")
                if a!=line:return None
                verified=True
            else:return None
            chain.append((self.visitor,i,(q,a)))
        return (r,b,tuple(chain))

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._suspended_testimony=self._suspended_testimony,None
        released=self._testimony_release
        if pending:
            close,slot,r,b,chain,gaps=pending
            if (not self._valid(close) or prior[1]-close[1]>8
                    or not all(self._valid(x) for x in chain+gaps)
                    or self._release_chain(slot,close)!=(r,b,chain)):
                pending=None
        reply,trace=super().turn(text)
        if trace.get("route")=="testimony_release" and released:
            close=self._question_binding()
            verified=self._release_chain(released,close)
            if verified:
                r,b,chain=verified
                self._suspended_testimony=(close,released,r,b,chain,())
            return reply,trace
        if not pending:return reply,trace
        close,slot,r,b,chain,gaps=pending
        topic=slot[2]
        route=trace.get("route")
        # Keep across fully answered distinct authored opinion questions only.
        # Any other intervention may change the inquiry, so invalidate.
        if (route=="opinion500" and trace.get("calls")==0 and not trace.get("unhandled")
                and len(trace.get("retrieved",[]))==1 and self.bank_topic and self.bank_topic!=topic
                and self.history[-1]==(raw,reply)):
            self._suspended_testimony=(close,slot,r,b,chain,gaps+(self._question_binding(),))
            return reply,trace
        if not(route=="repair" and trace.get("calls")==0 and self.history[-1]==(raw,reply)
               and self._return_topic(raw)==topic):
            return reply,trace
        line="Very well, let us return to those accounts. "+_REL[r]+" "+_BASIS[b]+" Neither account has been established."
        self.history[-1]=(raw,line);self._missed_answer=None
        trace.update(route="testimony_reentry",superseded_route="repair",topic=topic,
            retrieved=[BANK[topic].id+":testimony_reentry"],covered=[0],unhandled=[],
            release_turn=close[1],testimony_turn=slot[1][0][1],intervening_turns=len(gaps),
            source_relation=r,dispute_basis=b,claim_source="visitor_statement",
            verified_fact=False,evidence_received=False,independence_verified=False,
            opinion_changed=False,world_state_changed=False,commitment_created=False,
            question_resolved=False,assent_inferred=False)
        return line,trace
