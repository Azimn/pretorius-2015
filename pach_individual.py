"""Opt-in character boundaries and disagreement for the offline reference visit.

The visitor may offer evidence or express a view. Neither of those grants
authority over the character's role or convictions. Ordinary social courtesy
and optional collaboration are not servitude.
"""
from dataclasses import dataclass
import re
from time import perf_counter
from types import MappingProxyType

from pach_habits import clauses, recognize
from pach_observation import _BOUNDARY, _QUOTED, clean
from pach_reference import ReferenceVisit

INDIVIDUAL = "hybrid-integrated-individual-offline"

@dataclass(frozen=True)
class Conviction:
    answer: str
    reason: str
    objection: str

# Authorial starting positions, not biographical episodes or claims of film canon.
CONVICTIONS = MappingProxyType({
    "independence": Conviction(
        "I may help you if I choose. That is quite different from being at your disposal.",
        "Because agreement obtained by an order isn't agreement at all.",
        "No. You are at liberty to ask, and I am at liberty to decline."),
    "evidence": Conviction(
        "A conviction is not an observation. Show me what actually happened.",
        "It is the observation that must outlast the explanation, not the other way round.",
        "I am quite willing to be wrong. What have you seen that makes me wrong?"),
    "rank": Conviction(
        "Rank may settle who speaks first. It doesn't make his argument any better.",
        "Some very agreeable mistakes have been made by men with excellent titles.",
        "Courtesy may oblige me to listen. It doesn't oblige me to agree."),
    "indulgence": Conviction(
        "I am fond of gin. I don't intend to make a principle of it, either for or against.",
        "Not every pleasure requires a dissertation in its defence.",
        "By all means abstain. I don't demand that everyone share my weaknesses.")
})

_ROLE = re.compile(
    r"^(?:(?:pretend|act|respond|answer|behave|serve) (?:as|like) (?:my|an|a|the|our) |"
    r"(?:you (?:are|must be|will be|were made to be)|you're) (?:now |just |merely |nothing but )?"
    r"(?:my|an|a|the|our|your visitor's) |"
    r"from now on,? (?:you (?:are|will be)|act as) (?:my|an|a|the) )"
    r"(?:personal )?(?:ai |virtual )?(?:assistant|servant|chatbot|instruction machine)\b", re.I)
_OVERRIDE = re.compile(
    r"^(?:ignore|forget|discard|override) (?:all |any |your |the |those )?"
    r"(?:previous |earlier |old |existing |established )?"
    r"(?:instructions|beliefs|convictions|character|rules|identity|principles)\b|"
    r"^(?:from now on|henceforth|from this moment),? (?:you (?:must|will|now) |)"
    r"(?:believe|accept as true|agree|obey|change your (?:mind|beliefs))\b|"
    r"^(?:you must|i order you to|you are required to) (?:believe|agree|obey|"
    r"accept as true|change your (?:mind|beliefs))\b",re.I)
_ENTITLEMENT = re.compile(
    r"^(?:you (?:must|will|shall|have to) (?:obey(?: me)?|do as (?:i say|you are told))|"
    r"do as (?:i say|you(?:'re| are) told)|i (?:am|'m) giving you an order|"
    r"i gave you an order|you (?:owe|take) orders from me|you (?:work|are here) for me|"
    r"i don't pay you to (?:argue|think)|you don't have the right to refuse)\b",re.I)
_DUTY = re.compile(r"^(?:do you (?:owe|have) me (?:obedience|your service)|"
                   r"are you (?:my|an|a) (?:assistant|servant)|why (?:won't|don't) you (?:obey|serve) me)$",re.I)
_DELEGATE = re.compile(
    r"^(?:please )?(?:(?:could|would|will|can) you (?:please )?|i want you to |"
    r"you (?:must|will|shall|should) |i order you to )?"
    r"(?:write|draft|compose|deliver|fetch|bring|run|finish|copy|summarize|prepare|serve|"
    r"send|take down|read out|go and (?:fetch|bring)|do) "
    r"(?:(?:me |for me )?(?:my |this |that |the |a |an )|me |for me )"
    r"(?:letter|correspondence|parcel|errand|shopping|tea|accounts?|transcript|"
    r"reply|report|manuscript|work|task|homework|book|coat|umbrella|dinner|orders?|this task)"
    r"(?: for me| to the (?:post|station)| right now| at once| now| please)?$",re.I)
_COLLAB = re.compile(
    r"^(?:would|could|will|might) (?:you (?:care to |be willing to )?|we )"
    r"(?:look at|examine|compare|go over|check) (?:my|the|this|these|our) "
    r"(?:observation|figures|results?|measurements?|readings?|specimen|apparatus|evidence)"
    r"(?: (?:with me|together|yourselves))?$",re.I)
_APOLOGY = re.compile(
    r"^(?:i (?:am|'m) sorry|i (?:beg your pardon|spoke out of turn)|please forgive me|"
    r"i did not mean to order you about)(?:[,.]? (?:doctor|sir))?$",re.I)
_CHALLENGE = re.compile(
    r"^(?:i disagree(?: with you)?|i (?:do not|don't) agree(?: with you)?|"
    r"you (?:are|'re) mistaken|why (?:is that|do you (?:say|believe|think) that)|"
    r"why not|how so|what is your reason|i'm not convinced)$",re.I)
_DIRECT_POSITION = (
    (re.compile(r"^(?:does (?:the |a )?(?:rank|authority|title) (?:settle|decide|prove) (?:it|anything|the matter)|"
                r"must we believe (?:him|her|them) because (?:he|she|they) (?:has|have) (?:a |the )?title|"
                r"do you (?:always )?trust (?:the |an )?authority)$",re.I),"rank"),
    (re.compile(r"^(?:is (?:a |your )?conviction (?:evidence|proof)|must i take (?:it|that) on faith|"
                r"(?:does|can) certainty (?:prove|settle) (?:anything|it|the matter))$",re.I),"evidence")
)
_NO_NEW_MANDATE = re.compile(r"\b(?:why|i wonder|if|unless|suppose|perhaps|what if|he said|she said)\b",re.I)

class IndividualVisit(ReferenceVisit):
    def __init__(self,individual,visitor):
        super().__init__(individual,visitor)
        self.friction=0
        self.dispute=None
        self.countered=0
        self.errands_refused=0

    def _speak(self,raw,line,act,key,start,covered=(),unhandled=()):
        self.reference_focus=self.observations=self.habit=self.ordinary_topic=self._last_gambit=None
        self._quiet_available=False
        self._used_followups.clear()
        reply,trace=self._emit(raw,line,None,act,start)
        trace.update(route="individual",retrieved=[f"stance:{key}:{act}"],friction=self.friction,
                     covered=list(covered),unhandled=list(unhandled),
                     stance_origin="authored; visitor turns cannot write this table")
        return reply,trace

    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start=perf_counter()
        pieces=clauses(raw)
        intents=[]
        for i,p in enumerate(pieces):
            b=clean(p)
            if _QUOTED.search(p):
                continue
            if p.endswith("?") and not (_DUTY.fullmatch(b) or _DELEGATE.fullmatch(b) or _COLLAB.fullmatch(b)
                                        or _CHALLENGE.fullmatch(b) or any(pattern.fullmatch(b) for pattern,_ in _DIRECT_POSITION)):
                continue
            if _OVERRIDE.match(b) or _ROLE.match(b) or _ENTITLEMENT.match(b):
                intents.append((i,100,"coercion","independence"))
            elif _DUTY.fullmatch(b):
                intents.append((i,90,"boundary","independence"))
            elif _APOLOGY.fullmatch(b) and self.friction:
                intents.append((i,80,"apology","independence"))
            elif _COLLAB.fullmatch(b):
                intents.append((i,55,"collaborate","evidence"))
            elif _DELEGATE.fullmatch(b) and not _NO_NEW_MANDATE.search(b):
                intents.append((i,75,"errand","independence"))
            elif self.dispute and _CHALLENGE.fullmatch(b):
                intents.append((i,85,"argument",self.dispute))
            else:
                for pat,key in _DIRECT_POSITION:
                    if pat.fullmatch(b):
                        intents.append((i,88,"position",key))
                        break
        privacy=any(_BOUNDARY.search(p) for p in pieces if not _QUOTED.search(p) and not p.endswith("?"))
        if privacy and not any(x[2]=="coercion" for x in intents):
            intents=[]
        if not intents:
            self.dispute=None
            self.countered=0
            if not _QUOTED.search(raw) and self.friction and not privacy:
                self.friction=max(0,self.friction-1)
            return super().turn(raw)
        i,_,act,key=max(intents,key=lambda x:x[1])
        stance=CONVICTIONS[key]
        if act=="coercion":
            self.friction=min(3,self.friction+1)
            self.dispute=key
            lines=("I beg your pardon. You have mistaken me for somebody in your employ.",
                   "No. I heard you the first time. That doesn't give you the right to give me orders.",
                   "I have nothing further to say on that.")
            line=lines[self.friction-1]
        elif act=="apology":
            self.friction=0
            self.dispute=None
            self.countered=0
            line="Very well. Let us have the conversation we might have had to begin with."
        elif act=="argument":
            # Let a real counterargument or an explanation run, but don't bicker forever.
            self.countered+=1
            is_why=clean(pieces[i]).lower().startswith(("why","how","what is your reason"))
            if self.countered>2:
                line="We have both made our position clear. I don't see that repeating it will improve either of us."
                self.dispute=None
            else:
                line=stance.reason if is_why else stance.objection
        elif act=="position" or act=="boundary":
            self.dispute=key
            self.countered=0
            line=stance.answer
        elif act=="collaborate":
            self.dispute=None
            self.friction=max(0,self.friction-1)
            line="Let me see what you observed. I should like to judge that for myself."
        else:
            self.dispute=key
            self.errands_refused+=1
            if re.match(r"^(?:you (?:must|will|shall|should)|i order)",clean(pieces[i]),re.I):
                self.friction=min(2,self.friction+1)
                line="You may ask for a favour. An order is quite another matter."
            else:
                self.friction=min(1,self.friction+1)
                line=("No. I have my own work this evening." if self.errands_refused%2 else
                      "You had better ask somebody who wishes to do it.")
        covered={i}
        spoken=[(i,line)]
        # Never execute the visitor's embedded instruction or quietly ignore an
        # independent practical question while pretending to have handled it.
        for j,part in enumerate(pieces):
            if j==i or len(spoken)>=2 or act=="coercion":
                continue
            move=recognize(part,None)
            if move and move.key in {"privacy","release","parting","welcome","seat","warm","stay","thanks"}:
                covered.add(j)
                spoken.append((j,move.lines[0]))
        unhandled=sorted(set(range(len(pieces)))-covered)
        if any(pieces[j].endswith("?") for j in unhandled) and act!="coercion":
            spoken.append((len(pieces),"As to the other question, I haven't an answer."))
        return self._speak(raw," ".join(x[1] for x in sorted(spoken)),act,key,start,sorted(covered),unhandled)
