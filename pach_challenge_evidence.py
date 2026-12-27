"""An invited example or criterion, not a volunteered second argument."""
import re
from types import MappingProxyType
from pach_challenge_uptake import ChallengeUptakeVisit, challenge_uptake
from pach_opinion_challenge import CHALLENGES
from pach_motive_reciprocal import single_question
from pach_observation import clean
from pach_opinions500 import BANK

CHALLENGE_EVIDENCE = "hybrid-integrated-challenge-evidence-offline"
# Original hypothetical examples and revisable criteria; no historical claim.
PROOFS = MappingProxyType({
    "discovery named for its sponsor": (
        "Show me the dated laboratory notes. If the sponsor made the decisive observation himself, by all means put his name upon it.",
        "Suppose a banker buys a microscope and his assistant observes something new through it. Which of them discovered it? The bill scarcely answers that question."),
    "perfectly obedient experiment": (
        "Arrange a second trial in which the instrument is at liberty to give the opposite result. Agreement then would interest me considerably more.",
        "Imagine a balance that always settles upon the same weight, whatever one puts in its pan. Its fidelity to our expectations would be quite magnificent, and quite useless."),
    "apprentice who talks back": (
        "Let him point out something in the apparatus which we can examine together. A fault one can demonstrate is worth rather more than an argument over seniority.",
        "Suppose the boy notices a crack in the vessel before I put it over the flame. I should prefer a troublesome boy to a broken vessel."),
    "discoveries made by amateurs": (
        "I should want his account of the observation, the conditions under which he made it, and a second observer able to obtain the same result.",
        "Imagine two gentlemen looking at the same specimen. One has a chair at a university, the other a shop in the High Street. If only the shopkeeper sees the flaw, I shall want to hear from him."),
    "genteel coercion": (
        "Let him refuse the invitation and retain what he had before it was made. That would tell me rather more about the freedom of his choice.",
        "Suppose I offer a guest either supper or the loss of his lodging. I may have laid the table quite beautifully; I have scarcely made him a free invitation."),
    "tall tower as a place to work": (
        "Show me a way to bring up a heavy instrument without shaking it to pieces. Then I shall be considerably more inclined to admire the prospect.",
        "Imagine a microscope at the foot of a spiral stair. The sunrise at the top may be superb, but it will not carry the instrument upstairs."),
})
assert set(PROOFS)==set(CHALLENGES)
_CRITERION = re.compile(r"what would (?:convince you|count as evidence)", re.I)
_EXAMPLE = re.compile(r"can you give me a concrete example", re.I)

def challenge_evidence(raw, topic):
    if topic not in PROOFS or not single_question(raw):
        return None
    if _CRITERION.fullmatch(clean(raw)):
        return "criterion", PROOFS[topic][0]
    if _EXAMPLE.fullmatch(clean(raw)):
        return "hypothetical_example", PROOFS[topic][1]
    return None

class ChallengeEvidenceVisit(ChallengeUptakeVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._challenge_evidence = None

    def turn(self,text):
        raw=text.strip()
        prior=self._question_binding()
        pending,self._challenge_evidence=self._challenge_evidence,None
        reply,trace=super().turn(text)
        topic=trace.get("topic")
        if trace.get("route")=="opinion_challenge" and topic in CHALLENGES and reply==CHALLENGES[topic][1]:
            self._challenge_evidence=(self._question_binding(),topic,reply)
        elif (pending and pending[0]==prior and topic==pending[1]
              and trace.get("route")=="challenge_uptake"
              and trace.get("uptake_kind")=="continued_dissent"
              and challenge_uptake(raw,topic)==("continued_dissent",reply)):
            # One explicitly contested turn can preserve access, never reopen
            # after ordinary uptake, a pivot, or a repeated request.
            self._challenge_evidence=(self._question_binding(),topic,pending[2])
        if not (pending and pending[0]==prior and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        topic=pending[1]
        result=challenge_evidence(raw,topic)
        if result is None:return reply,trace
        kind,line=result
        self.history[-1]=(raw,line)
        self._missed_answer=None
        trace.update(route="challenge_evidence",superseded_route="repair",
                     retrieved=[BANK[topic].id+":challenge_evidence:"+kind],
                     covered=[0],unhandled=[],topic=topic,evidence_kind=kind,
                     basis_reply=prior[2][1],basis_challenge=pending[2],
                     verified_fact=False,durable_preference=False,
                     commitment_created=False,assent_inferred=False)
        return line,trace
