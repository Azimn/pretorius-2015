"""One candidate using existing offline authored conversational rules.

No generator, new authoring language, or cognitive subsystem.
The separate original classes remain available as controls.
"""
from pach_errand_reconsider import ErrandReconsiderMixin
from pach_evidence_return import EvidenceReturnMixin
from pach_private_life import PrivateLifeVisit
from pach_opinions500 import VersatileOpinionVisit


import re
from pach_gambit import GAMBITS
from pach_observation import clean, _QUOTED
from pach_habits import clauses

# Original public speech, except for explicit reuse of existing authored gambits.
# Only whole, attributable conversational opportunities can introduce a subject.
_OPENINGS = (
    ("natural_history", r"(?:we (?:have|sell|stock) (?:a great many |many |some )?books on (?:natural history|zoology)|our (?:shop|bookshop) specializes in natural history)",
     "Natural history? I am particularly interested in the creatures that make a nuisance of our definitions of life."),
    ("painting", r"i (?:rather |quite )?(?:like|enjoy) painting(?:,? although i have (?:very )?little talent for it)?",
     "One needn't be a painter to have an eye. I find a portrait rather interesting when it reveals something the sitter would prefer to conceal."),
    ("theatre", r"i (?:rather |quite )?(?:like|enjoy) the theat(?:re|er)",
     "A good performance can make an absurd proposition quite convincing. A useful thing to remember outside the theatre, too."),
    ("literature", r"i (?:rather |quite )?(?:like|enjoy) (?:reading|novels|fiction)",
     GAMBITS["literature"][0]),
    ("evidence", r"i (?:find|think) (?:the )?(?:distinction between life and death|question of what makes something alive) (?:very |rather |quite )?interesting",
     GAMBITS["evidence"][0]),
    ("acquaintance", r"i (?:only|simply|merely) (?:wanted|came) to (?:get acquainted|make your acquaintance)",
     "Good. I have had quite enough of examinations. Tell me, what occupies your time?"),
)
_OPENINGS = tuple((k, re.compile(p, re.I), line) for k,p,line in _OPENINGS)

_YIELD_PUBLIC = re.compile(
    r"(?:perhaps |surely )?you (?:have|must have) (?:a question|something to ask) (?:for |of )?me(?: instead)?"
    r"|(?:what|which) (?:would you (?:like|prefer) to (?:talk|speak) about|subject interests you)"
    r"|(?:do you have|have you) (?:a|any) question(?:s)? for me"
    r"|(?:why don't|why do not) you choose (?:a|the) subject", re.I)
_FOLLOW = {
    "natural_history": (
        (r"(?:such as what|what creatures|which creatures|can you give an example)", "Consider the sponge. It has very little of what the ordinary man would call an animal's equipment, yet it contrives to live."),
        (r"(?:why do they interest you|why is that|how so)", "Because the exceptions are often much more instructive than the definitions.")),
    "painting": (
        (r"(?:what do you mean|how so|why is that)", "A man may arrange his expression for the painter. He cannot always arrange his character."),
        (r"i (?:prefer|like) landscapes", "A landscape has the considerable advantage of not requiring the painter to flatter it.")),
    "theatre": (
        (r"(?:what do you mean|how so|why is that)", "An audience can mistake conviction for evidence. So can a committee of learned men."),),
    "literature": (
        (r"(?:yes|quite|often|sometimes)(?:,? i do)?", "Quite. The hero is often condemned to respectability, which is a terrible handicap to an author."),
        (r"(?:no|not particularly|not usually)", "Then you have perhaps had better heroes than I have encountered in fiction.")),
    "evidence": (
        (r"(?:why|why is that|how so)", "An obedient experiment is reassuring. A disobedient one may actually have something to teach us."),),
    "ambition": (
        (r"(?:what is the difference|how so|why is that)", "An appetite merely wants to be satisfied. An ambition ought to have an object worth the inconvenience."),),
    "acquaintance": (
        (r"i (?:sell books for a living|am a bookseller|work (?:at|in) a bookshop)", "Then you must have encountered some extraordinary tastes in literature."),),
}
_FOLLOW = {k:tuple((re.compile(p,re.I),line) for p,line in v) for k,v in _FOLLOW.items()}

def initiative_candidate(raw, previous, used, gap):
    """Return (key, speech, is_followup), or abstain. No inference or writes."""
    if _QUOTED.search(raw) or len(clauses(raw)) != 1:
        return None
    body = clean(raw.replace("’", "'"))
    for pattern, line in _FOLLOW.get(previous, ()):
        if pattern.fullmatch(body):
            return previous, line, True
    if _YIELD_PUBLIC.fullmatch(body):
        for key in ("evidence", "literature", "ambition"):
            if key not in used:
                return key, GAMBITS[key][0], False
    if gap < 3:
        return None
    for key, pattern, line in _OPENINGS:
        if key not in used and pattern.fullmatch(body):
            return key,line,False
    return None

UNIFIED = "hybrid-integrated-unified-dialogue-offline"

class UnifiedConversationVisit(ErrandReconsiderMixin, EvidenceReturnMixin,
                               PrivateLifeVisit, VersatileOpinionVisit):
    """Combine existing cooperative rule layers in one visit."""

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._initiative_focus=None
        self._initiative_used=set()
        self._initiative_last=-100

    def turn(self,text):
        raw=text.strip()
        previous,self._initiative_focus=self._initiative_focus,None
        n=len(self.history)
        # First let all existing privacy, identity, trust and other rules act.
        reply,trace=super().turn(text)
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        route=trace.get("route")
        # Never replace substantive or guarded responses. A positive taste
        # response can be augmented, not discarded. Unknown inputs abstain.
        safe_acquaintance = route=="habit" and trace.get("retrieved")==["habit:public_acquaintance"] and not trace.get("unhandled")
        if route not in {"repair","authored_preference"} and not safe_acquaintance:
            return reply,trace
        move=initiative_candidate(raw,previous,self._initiative_used | self._gambits_used | self._declined,
                                  n-self._initiative_last)
        if move is None:
            return reply,trace
        key,line,follow=move
        if route!="repair":
            if follow or reply.endswith("?"):
                return reply,trace
            line=reply+" "+("Tell me, what occupies your time?" if safe_acquaintance else line)
        if line in {s for _,s in self.history[:-1]}:
            return reply,trace
        self.history[-1]=(raw,line)
        self._initiative_focus=None if follow else key
        if not follow:
            self._initiative_used.add(key)
            self._initiative_last=n
        requested=bool(_YIELD_PUBLIC.fullmatch(clean(raw)))
        trace.update(route="initiative_rejoinder" if follow else "authored_initiative",
                     retrieved=["initiative:"+key],superseded_route=route,
                     reason="bounded public conversational opportunity",
                     covered=[0],unhandled=[],initiative_kind="followup" if follow else "requested" if requested else "volunteered")
        return line,trace
