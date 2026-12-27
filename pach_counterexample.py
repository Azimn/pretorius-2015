"""Treat a reported counterexample as relevant testimony, not established evidence."""
import re
from types import MappingProxyType
from pach_challenge_evidence import ChallengeEvidenceVisit, PROOFS
from pach_missed_answer import single_statement
from pach_observation import clean
from pach_opinions500 import BANK

COUNTEREXAMPLE = "hybrid-integrated-counterexample-offline"
# Original dialogue; the visitor's statement is not an observation by the Doctor.
COUNTERS = MappingProxyType({
    "discovery named for its sponsor": (
        r"(?:but )?the sponsor (?:himself made the decisive observation|made the decisive observation himself)",
        "If he made the observation himself, I have no quarrel with the name. Let me see the notes; the distinction is quite important."),
    "perfectly obedient experiment": (
        r"(?:but )?the second trial (?:gave|produced) the opposite result",
        "Ah, now that would be interesting. Were the conditions the same? I should not call an experiment obedient merely because I dislike its answer."),
    "apprentice who talks back": (
        r"(?:but )?the apprentice (?:found|noticed) a crack in the vessel",
        "In that case his objection deserves examination. If there really is a crack, I would sooner replace the vessel than the boy."),
    "discoveries made by amateurs": (
        r"(?:but )?a second observer (?:obtained the same result|reproduced the result)",
        "A second account would be welcome. I should want to know whether he examined it independently; two men can repeat the same mistake."),
    "genteel coercion": (
        r"(?:but )?he (?:refused|declined) and kept his lodging",
        "If that is what happened, the fellow may genuinely have had a choice. I cannot fault the invitation merely for being elegant."),
    "tall tower as a place to work": (
        r"(?:but )?the instrument (?:reached|arrived at) the top undamaged",
        "So you tell me. I should be delighted to see how it was carried upstairs; a successful method would do more for my opinion of the tower than the view."),
})
assert set(COUNTERS)==set(PROOFS)

def counterexample(raw, topic):
    entry=COUNTERS.get(topic)
    if entry is None or not single_statement(raw):
        return None
    return entry[1] if re.fullmatch(entry[0],clean(raw),re.I) else None

class CounterexampleVisit(ChallengeEvidenceVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._counterexample=None

    def _counter_line(self,raw,topic):
        return counterexample(raw,topic)

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._counterexample=self._counterexample,None
        reply,trace=super().turn(text)
        topic=trace.get("topic")
        kind=trace.get("evidence_kind")
        if (trace.get("route")=="challenge_evidence" and topic in PROOFS and
                kind in ("criterion","hypothetical_example") and
                reply==PROOFS[topic][int(kind=="hypothetical_example")]):
            self._counterexample=(self._question_binding(),topic,kind)
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic,kind=pending[1:]
        line=self._counter_line(raw,topic)
        if line is None:return reply,trace
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="counterexample",superseded_route="repair",
                     retrieved=[BANK[topic].id+":counterexample"],covered=[0],unhandled=[],
                     topic=topic,basis_reply=prior[2][1],basis_evidence_kind=kind,
                     visitor_claim=raw,claim_source="visitor_statement",
                     verified_fact=False,durable_preference=False,
                     commitment_created=False,assent_inferred=False)
        return line,trace
