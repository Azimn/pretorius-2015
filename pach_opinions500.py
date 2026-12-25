"""Original, read-only character repertoire. No generator and no visitor writes."""
from dataclasses import dataclass
from pathlib import Path
import re
from time import perf_counter
from types import MappingProxyType

from pach_film_opinions import FilmOpinionVisit
from pach_commons import opinion_surface
from pach_habits import clauses, recognize
from pach_individual import _ENTITLEMENT, _OVERRIDE, _ROLE
from pach_observation import _BOUNDARY, _QUOTED, clean

OPINIONS500 = "hybrid-integrated-opinions500-offline"
_PATH=Path(__file__).resolve().parent/"authored"/"opinions500"

_PROMPT=re.compile(
    r"^(?:what (?:do you (?:think|make) (?:of|about)|is your (?:opinion|view) (?:of|on|about))|"
    r"what(?:'s| is) your (?:opinion|view) (?:on|of|about)|how do you feel about|"
    r"where do you stand on|what would you say about|tell me what you think (?:of|about)|"
    r"do you (?:approve of|admire|like|trust)|what about) (?P<topic>.+)$", re.I)
_VERDICT=re.compile(r"^(?:is|are) (?P<topic>.+?) (?:a good idea|worthwhile|a virtue|a serious matter)$",re.I)
_DIRECT=re.compile(r"^(?:who (?:owns|decides)|what|how|why|where|would|could|should|can|is|are|do|does|did|must)\b",re.I)
_IGNORE_HYPOTHETICAL=re.compile(r"\b(?:pretend|roleplay)\b|^\s*(?:if|unless|suppose|my|our|he|she|they)\b",re.I)
_ABSTAIN=re.compile(
    r"\b(?:where (?:is|are)|when (?:did|was)|what year|a definition of|what does .+ mean|"
    r"what caused|who invented|how (?:can|do|should) i|how (?:can|do|should) we|"
    r"was it .+ that|find me|what would you do to)\b",re.I)
_WHY=re.compile(r"(?:why|why is that|why do you say that|how so|what makes you say (?:that|so))",re.I)
_CHALLENGE=re.compile(r"(?:i disagree(?: with you)?|i don't agree(?: with you)?|"
                      r"i do not agree(?: with you)?|i am not convinced|i'm not convinced|surely not)",re.I)
_RELATED=re.compile(r"(?:and what else|tell me something related|what does that bring to mind|"
                    r"where does that lead us|go on about that)",re.I)
_CLOSED=re.compile(r"^(?:never mind|let(?: us|'s) (?:leave|drop)\s|(?:please )?(?:leave|drop) (?:that|it|the subject))",re.I)

# Adapted behavioral distinction from Stanford Chirpy Cardinal opinion2
# utils.py and opinion_response_generator.py, upstream a43f0cf3cc21c406a4acd60428d53c44c15f5947.
# See evaluation/baked/donors/CARDINAL_SALVAGE.md for provenance and AGPL review.
_DISAGREEMENT_REASON=re.compile(
    r"i (?:disagree(?: with you)?|don't agree(?: with you)?|do not agree(?: with you)?)"
    r",? (?:because|since|cause) (?P<reason>.+)",re.I)

def topic_key(text):
    body=re.sub(r"[^a-z0-9 ']+"," ",text.lower().replace("’","'"))
    body=re.sub(r"\s+"," ",body).strip()
    return re.sub(r"^(?:a|an|the) ","",body)

@dataclass(frozen=True)
class Card:
    id: str
    group: str
    topic: str
    speech: str

def load_bank(path=_PATH):
    rec={}
    speakers=set()
    groups={}
    for source in sorted(path.glob("0*.txt")):
        group=None
        for lineno,line in enumerate(source.read_text().splitlines(),1):
            if not line:
                continue
            if line.startswith("# "):
                group=line[2:]
                if group in groups:
                    raise ValueError(f"repeat group: {group}")
                groups[group]=0
                continue
            if group is None or line.count("|")!=1:
                raise ValueError(f"malformed opinion: {source}:{lineno}")
            topic,speech=map(str.strip,line.split("|"))
            k=topic_key(topic)
            if not k or not speech or k in rec or speech in speakers:
                raise ValueError(f"empty or duplicate opinion: {source}:{lineno}")
            rec[k]=Card("500:"+group+":"+k.replace(" ","-"),group,topic,speech)
            speakers.add(speech)
            groups[group]+=1
    if len(rec)!=500 or len(groups)!=20 or any(n!=25 for n in groups.values()):
        raise ValueError("expected 500 distinct replies, 20 groups of 25")
    return MappingProxyType(rec)

BANK=load_bank()

def keyed(text):
    key=topic_key(text)
    if key not in BANK:
        raise ValueError(f"missing opinion: {text}")
    return key

def load_support():
    rules=[]
    for line in (_PATH/"aliases.tsv").read_text().splitlines():
        topic,*p=line.split("\t")
        if len(p)<2:
            raise ValueError(f"semantic alias needs two independent cues: {topic}")
        rules.append((keyed(topic),tuple(re.compile(x,re.I) for x in p)))
    rejoinders={}
    for line in (_PATH/"rejoinders.tsv").read_text().splitlines():
        topic,act,speech=line.split("|")
        key=(keyed(topic),act)
        if act not in {"why","challenge"} or key in rejoinders or not speech:
            raise ValueError(f"invalid rejoinder: {topic}")
        rejoinders[key]=speech
    bridges={}
    for line in (_PATH/"bridges.tsv").read_text().splitlines():
        src,dst=map(keyed,line.split("|"))
        if src==dst or src in bridges:
            raise ValueError(f"invalid bridge: {src}")
        bridges[src]=dst
    return tuple(rules),MappingProxyType(rejoinders),MappingProxyType(bridges)

ALIASES,REJOINDERS,BRIDGES=load_support()

# A named subject release is not permission to infer a physical act or
# discard unrelated memories. Only the active authored topic, or its
# immediately connected authored bridge source, licenses this one-turn stop.
_NAMED_RELEASE = re.compile(
    r"(?:(?:actually|well|rather),? )?(?:let us|let's) leave "
    r"(?P<subject>[a-z][a-z ']{0,80}?) alone(?:,? please)?", re.I)
_RELEASE_ALIASES = {"clock": "repaired clock", "clocks": "repaired clock"}


def named_opinion_release(part, old, history):
    if not old or part.rstrip().endswith("?") or _QUOTED.search(part):
        return False
    m = _NAMED_RELEASE.fullmatch(clean(part).replace("’", "'"))
    if not m:
        return False
    subject = topic_key(m["subject"])
    key = _RELEASE_ALIASES.get(subject, subject)
    if key not in BANK:
        return False
    if key == old:
        return True
    # A bridge relation in the catalog is not evidence the visitor heard it.
    # Require the actual adjacent prior source and the current destination.
    lines = {BANK[key].speech, REJOINDERS.get((key, "why")), REJOINDERS.get((key, "challenge"))}
    return (BRIDGES.get(key) == old and len(history) >= 2
            and history[-1][1] == BANK[old].speech and history[-2][1] in lines)


def lookup(part):
    if _QUOTED.search(part) or _IGNORE_HYPOTHETICAL.search(part) or _ABSTAIN.search(part):
        return None
    body=re.sub(r",? (?:doctor pretorius|doctor|sir)$","",clean(part),flags=re.I)
    body=re.sub(r"^(?:and|well|then),? +","",body,flags=re.I)
    m=_PROMPT.fullmatch(body) or _VERDICT.fullmatch(body)
    if m and (part.endswith("?") or body.lower().startswith("tell me ")):
        key=topic_key(m["topic"])
        if key in BANK:
            return key,"exact"
    if not part.endswith("?") or not _DIRECT.match(body):
        return None
    matched={key for key,parts in ALIASES if all(p.search(body) for p in parts)}
    if len(matched)==1:
        return next(iter(matched)),"semantic"
    return None

class OpinionBankVisit(FilmOpinionVisit):
    """Extend the film experiment without changing any preceding mode."""
    def __init__(self,individual,visitor):
        super().__init__(individual,visitor)
        self.bank_topic=None
        self.bank_used=set()

    def _lookup(self,part):
        return lookup(part)

    def _contextual(self,part,old):
        return None

    def _protected(self,part):
        return False

    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start=perf_counter()
        old,self.bank_topic=self.bank_topic,None
        parts=clauses(raw)
        for part in parts:
            if _QUOTED.search(part):
                continue
            b=clean(part)
            move=recognize(part,None)
            if any(pattern.match(b) for pattern in (_ROLE,_OVERRIDE,_ENTITLEMENT)):
                return super().turn(raw)
            named_release = len(parts)==1 and named_opinion_release(part,old,self.history)
            if self._protected(part) or _CLOSED.match(b) or named_release or _BOUNDARY.search(b) or (move and move.key in
                {"privacy","release","parting","loss","family_news","concern","privacy_and_news"}):
                if old and len(parts)==1 and (_CLOSED.match(b) or named_release):
                    r,t=self._emit(raw,"Very well. We needn't stay with it.",None,"opinion topic released",start)
                    t["route"]="opinion500_release"
                    return r,t
                return super().turn(raw)
        found=[]
        # Repair the ownership of an argument without inventing a visitor belief.
        # Only a genuinely delivered contextual rejoinder licenses this action.
        # Cardinal complaint / clarification distinction; no classifier imported.
        if old and self.history and not _QUOTED.search(raw):
            previous_input, previous_reply = self.history[-1]
            prior_argument = any(dst == old and speech == previous_reply
                                 for _, _, dst, speech in _CONTEXT)
            prior_report = bool(re.match(
                r"(?:he|she|they|my colleague|my friend) (?:said|says?|thinks?|believes?)\b",
                previous_input, re.I))
            prior_direct = bool(_DISAGREEMENT_REASON.fullmatch(clean(previous_input)))
            body = clean(raw).replace("’", "'")
            correction = (not raw.endswith("?") and re.fullmatch(
                r"(?:(?:no|actually|sorry),? )?(?:that|it) (?:was|is) "
                r"(?:his|her|their|my (?:colleague|friend)'s) "
                r"(?:argument|opinion|view|position|claim),? not mine",
                body, re.I))
            acknowledgment = "I beg your pardon. I shall not take it for your opinion."
            if (correction and prior_argument and (prior_direct or prior_report)
                    and "ownership_correction" not in self.bank_used):
                found = [(0, old, "ownership_correction", acknowledgment)]
                parts = [raw]
            # The visitor may request a verdict on the same argument rather
            # than restating it. Use a fresh authored reason, not a new bank.
            elif (raw.endswith("?") and
                  ((prior_argument and prior_report) or
                   (previous_reply == acknowledgment and "ownership_correction" in self.bank_used)) and
                  re.fullmatch(
                      r"(?:what do you (?:think|make) of (?:it|that|(?:his|her|their) (?:argument|claim|opinion|view))"
                      r"|(?:do|would) you agree with (?:him|her|them))", body, re.I)):
                recent = {spoken for _, spoken in self.history[-6:]}
                for action in ("why", "challenge"):
                    line = REJOINDERS.get((old, action))
                    if line and action not in self.bank_used and line not in recent:
                        found = [(0, old, action, line)]
                        parts = [raw]
                        break
        if not found and old and len(parts)==1 and not _QUOTED.search(raw):
            contextual=self._contextual(raw,old)
            if not contextual:
                # Cardinal opinion2 distinguishes an opinion from the reason
                # already supplied for it (utils.py: LikeRegex/DislikeRegex).
                # Only pass a direct disagreement's reason to the existing
                # topic-bound recognizer. Never guess at an unknown reason.
                reason=_DISAGREEMENT_REASON.fullmatch(clean(raw))
                if reason and not raw.endswith("?"):
                    contextual=self._contextual(reason["reason"],old)
                    if not contextual and "clarify_reason" not in self.bank_used:
                        # Unknown relevance is not evidence of an irrelevant argument.
                        # Ask for the missing connection once, retaining the topic.
                        contextual=(old,"clarify_reason","How does that bear on the matter?")
            if contextual:
                key,mode,line=contextual
                found=[(0,key,mode,line)]
        # Reported arguments are not visitor beliefs. Reuse only a grounded
        # contextual rejoinder, without passing the quote to stance handling.
        # Cardinal acknowledgment/complaint behavior, locally adapted; see inventory.
        if old and not found and not raw.endswith("?") and not self._protected(raw):
            report = re.fullmatch(
                r"(?:he|she|they|my colleague|my friend) (?:said|says?|thinks?|believes?)"
                r",? (?:that )?['\"]?(?:i disagree because )?(.+?)['\"]?[.!]?",
                raw.replace("’", "'"), re.I)
            if report and not re.search(r"\b(?:not|never|unless|if|pretend|roleplay)\b", report[1], re.I):
                claim = report[1].rstrip("'\".! ")
                contextual = self._contextual(claim, old)
                if contextual:
                    key, mode, line = contextual
                    if line not in {spoken for _, spoken in self.history[-6:]}:
                        found = [(0, key, mode, line)]
                        parts = [raw]
        for i,part in enumerate(parts):
            if found and len(parts)==1:
                break
            h=self._lookup(part)
            if h:
                key,mode,*custom=h
                card=BANK[key]
                # If a visitor naturally rephrases an opinion they just heard,
                # offer a grounded reason where that opinion has one.
                alternate=REJOINDERS.get((key,"why")) if mode=="semantic" and key==old and "why" not in self.bank_used else None
                found.append((i,key,"why" if alternate else mode,alternate or (custom[0] if custom else card.speech)))
        if not found and old and len(parts)==1 and not _QUOTED.search(raw):
            b=clean(raw)
            move=("why" if _WHY.fullmatch(b) else "challenge" if _CHALLENGE.fullmatch(b) else
                  "related" if _RELATED.fullmatch(b) else None)
            # Adapt Cardinal opinion2's action-space filtering and used
            # reason exclusion to the native bank; no new sentiment store.
            # A fresh grounded explanation can answer a bare challenge
            # when a dedicated challenge line is unavailable or spent.
            if move:
                recent={spoken for _,spoken in self.history[-6:]}
                actions=[move, "why"] if move=="challenge" else [move]
                for action in actions:
                    if action in self.bank_used:
                        continue
                    if action=="related" and old in BRIDGES:
                        dst=BRIDGES[old]
                        if BANK[dst].speech not in recent:
                            found=[(0,dst,"related",BANK[dst].speech)]
                    elif (old,action) in REJOINDERS:
                        line=REJOINDERS[(old,action)]
                        if line not in recent:
                            found=[(0,old,action,line)]
                    if found:
                        break
                # Cardinal opinion2 solicits a reason as a distinct action.
                # Once grounded arguments are exhausted, invite the visitor's
                # objection once, rather than repeating or abandoning the topic.
                if (not found and move=="challenge" and not raw.endswith("?")
                        and "solicit_reason" not in self.bank_used):
                    line="What is your objection, precisely?"
                    if line not in recent:
                        found=[(0,old,"solicit_reason",line)]
        if not found:
            return super().turn(raw)
        out=found[:2]
        used={x[0] for x in out}
        public=[(i,line) for i,_,_,line in out]
        for i,part in enumerate(parts):
            if i not in used and len(public)<2:
                m=recognize(part,None)
                if m and m.key in {"welcome","seat","warm","set_down","stay","thanks"}:
                    public.append((i,m.lines[0]))
                    used.add(i)
        skipped=sorted(set(range(len(parts)))-used)
        questions=[i for i in skipped if parts[i].endswith("?") and not _QUOTED.search(parts[i])]
        line=" ".join(s for _,s in sorted(public))
        if questions:
            line+=" I haven't an answer to the other question."
        _,key,mode,_=out[-1]
        if not questions:
            self.bank_topic=key
            if mode in {"exact","semantic","related","statement","situated"} and (mode != "statement" or key != old):
                self.bank_used.clear()
            self.bank_used.add(mode)
        self.film_active=self.habit=self.ordinary_topic=self.reference_focus=self.observations=self.dispute=self._last_gambit=None
        self._quiet_available=False
        self._used_followups.clear()
        r,t=self._emit(raw,line,None,"authored opinion repertory",start)
        t.update(route="opinion500",retrieved=[BANK[k].id+":"+m for _,k,m,_ in out],
                 covered=sorted(used),unhandled=skipped,voice="original inferred Pretorius opinion")
        return r,t


# A separate experimental mode retains the exact original question bank as a control.
# Use bounded proposition families rather than loose keyword matching. No visitor
# statement is written into the authored bank or treated as a verified belief.
VERSATILE = "hybrid-integrated-versatile-opinions-offline"
_STANCE = re.compile(r"^(?:i (?:think|believe|suspect|maintain|doubt|find|admire|dislike|trust|don't trust|do not trust|object to|approve of|cannot approve of)|in my opinion,?|surely|it seems to me(?: that)?)\s+(.+)$",re.I)
_REPORTED = re.compile(r"\b(?:said|says|told|claims?|according to|pretend|roleplay|suppose|unless)\b|^if\b",re.I)
_VULNERABLE = re.compile(r"\b(?:my|our) (?:old |dear |close )?(?:friend|father|mother|brother|sister|wife|husband|child|son|daughter|aunt|uncle)\b.{0,60}\b(?:died|dead|passed away|gravely ill)\b",re.I)
_BOUNDARY_EXTRA = re.compile(r"^(?:forgive me,? )?i (?:would|should) rather not (?:dwell on|speak of|talk about|discuss) (?:it|that|this|the subject)\b",re.I)

# Original spoken alternatives for recurring situations. A topic can have
# multiple independent cues, but only a unique full-clause match is accepted.
_SITUATIONS = (
    ("using the same apparatus twice",r"(?:the|my|this) (?:instrument|apparatus|gauge|meter) (?:gives?|gave|shows?|showed) (?:me )?(?:the )?same (?:reading|figure|result) (?:each time|every time|on every (?:attempt|trial))",
     "Then try another instrument. The first may be faithfully repeating its own mistake."),
    ("a dinner invitation you cannot refuse",r"my (?:landlady|host|hostess|neighbou?r|friend|colleague) (?:insists|expects|demands) (?:that )?i (?:attend|come to|go to) (?:his|her|their|the) (?:dinner|supper|party)(?: (?:tomorrow|tonight|on \w+))?",
     "Is it an invitation or a summons? There is a difference, you know."),
    ("an invitation that allows a refusal",r"does (?:politeness|courtesy|gratitude) (?:oblige|require) me to (?:go|attend|accept)",
     "No. It obliges you to decline civilly, if you decline at all."),
    ("confidence borrowed from a title",r"(?:the|my) (?:superintendent|director|professor|chairman|superior) (?:says|thinks|believes) (?:that )?his (?:position|rank|title|office) entitles him to (?:decide|determine) what is (?:true|right|correct)",
     "His position entitles him to a chair, I daresay. What has he actually examined?"),
    ("a visitor who does not drink",r"i (?:never|rarely|hardly ever) (?:drink|touch) (?:gin|spirits|alcohol|wine)|i (?:don't|do not|never) (?:drink|care for) (?:gin|spirits|alcohol|wine)",
     "Then don't. I have no wish to make a convert of you."),
    ("cigars kept for guests",r"i (?:have )?(?:never (?:much )?cared|don't (?:much )?care|do not care) for cigars",
     "That leaves one more for me."),
    ("serving sherry when one prefers gin",r"a (?:little|glass of) gin would be (?:very |most |quite )?welcome(?: after (?:that|the|my) walk)?",
     "I can think of worse conclusions to a walk."),
)
_SITUATIONS=tuple((keyed(k),re.compile(p,re.I),line) for k,p,line in _SITUATIONS)
# Scoped rejoinders respond to the substance, not merely the presence of 'but'.
# Keep the topic alive only when a reply is actually grounded in it.
_CONTEXT = (
    ("mistaking precision for accuracy",r"(?:the|my|this) (?:instrument|apparatus|gauge|meter) (?:gives?|gave|shows?|showed) (?:me )?(?:the )?same (?:reading|figure|result) (?:each time|every time|on every (?:attempt|trial))",
     "using the same apparatus twice","Then try another instrument. The first may be faithfully repeating its own mistake."),
    ("using the same apparatus twice",r"(?:but |surely |but surely )?(?:(?:agreement|consistency|repetition|the same result) (?:is worth something|counts for something|must count for something|is evidence)|(?:repeated|identical|consistent|matching) (?:readings|results|measurements|figures) (?:prove|show|establish|demonstrate|confirm) (?:that )?(?:(?:the|this|our) (?:instrument|apparatus|gauge|meter) (?:is|must be) (?:sound|accurate|reliable|correct)|(?:the|its) (?:accuracy|reliability|correctness)))",
     "using the same apparatus twice","Certainly. It is evidence of consistency. I should still like to know what the instrument is consistent about."),
    ("confidence borrowed from a title",r"he has not (?:examined|looked at|tested) the (?:apparatus|instrument|evidence)(?: himself)?",
     "confidence borrowed from a title","Then he has dispensed with the interesting part of the inquiry."),
    ("a dinner invitation you cannot refuse",r"(?:he|she|they) (?:says?|thinks?|believes?) (?:that )?my absence would (?:look|seem|be) (?:ungrateful|rude|impolite)",
     "a dinner invitation you cannot refuse","You may be grateful without being hungry for the company."),
    ("cigars kept for guests",r"(?:do you consider|is) (?:that|it) (?:a )?vice",
     "cigars kept for guests","Not caring for cigars? Certainly not. I reserve the vice for myself."),
)
_CONTEXT=tuple((keyed(k),re.compile(p,re.I),keyed(dst),line) for k,p,dst,line in _CONTEXT)


# Conservative symbolic reductions, following AIML's reusable input reductions
# and Alpha's previous-reply holders (research/rule_donors/atlas/README.md).
# Rewrite only an equivalent surface construction; never strip negation or
# transform quoted/reported language into an assertion.
def _reduce_surface(body):
    body = body.replace("’", "'")
    body = re.sub(r"\b(on|in) each (trial|attempt)\b", r"on every \2", body, flags=re.I)
    body = re.sub(r"\b(on|in) every (trial|attempt)\b", r"on every \2", body, flags=re.I)
    body = re.sub(r"\b(expects|requires) me to (?=(?:attend|come to|go to)\b)",
                  r"\1 that I ", body, flags=re.I)
    body = re.sub(r",?\s+surely$", "", body, flags=re.I)
    return body

_DISTRUST = re.compile(
    r"i (?:distrust|doubt|do not trust|don't trust|cannot trust|can't trust) "
    r"(?:a|the|this|that|my) (?:fine-looking|handsome|polished|shiny|beautiful) "
    r"(?:apparatus|instrument|instrumentation)", re.I)

_RANK_CONCESSION = re.compile(
    r"(?:(?:but|surely) )?(?:(?:his|her|their) )?(?:experience|training|expertise) "
    r"(?:(?:ought to|should|must|does) (?:count|matter)|counts|matters)(?: (?:in (?:his|her|their) favou?r|for something))?",
    re.I)

# Original speech, not historical chatbot text or film quotations. These
# responders address the visitor's expressed situation without asserting that
# Pretorius performed an action, witnessed an event or knows a missing fact.
_SOCIAL_REDUCTION = tuple((key, re.compile(pattern, re.I), line) for key, pattern, line in (
    ("bereavement",
     r"(?:my|our) (?:old |dear |close )?(?:friend|father|mother|brother|sister|wife|husband|child|son|daughter|aunt|uncle) "
     r"(?:died|passed away)(?: (?:in the (?:spring|summer|autumn|winter)|last (?:week|month|year)|recently|yesterday|this (?:week|month|year)))?",
     "I'm sorry to hear it. Were you close?"),
    ("release",
     r"(?:forgive me,? )?i (?:would|should) rather not (?:dwell on|speak of|talk about|discuss) (?:it|that|this|the subject)",
     "Of course. We needn't discuss it."),
    ("window",
     r"(?:would|do) you (?:object|mind) if i (?:opened|open) (?:a|the) window",
     "Not at all. A little air would do no harm."),
    ("tea",
     r"i (?:prefer|rather like|usually drink) tea (?:in the afternoon|after lunch|after supper|in the morning)",
     "A perfectly respectable habit. I prefer mine rather strong."),
    ("train",
     r"i (?:think|suspect|fear) (?:that )?(?:my|the) train (?:may|might|will) be late",
     "An inconvenient business. Have you far to go?"),
    ("travel",
     r"i (?:have been|am) (?:considering|thinking about) a (?:journey|trip|visit) to [a-z][a-z -]{1,40}",
     "For pleasure, or have you business there?"),
    ("lost_property",
     r"i (?:think|suspect|believe) (?:that )?my (?:coat|hat|umbrella|bag|gloves) (?:is|are|may be|might be) at the station",
     "I'd inquire at the station before you give it up for lost."),
    ("conflicting_reports",
     r"i (?:have been given|have heard|heard|received) two (?:different|conflicting|contradictory) accounts of (?:the|a) (?:discovery|experiment|incident)",
     "Did either account come from somebody who was actually there?"),
    ("unknown_experiment",
     r"do you think (?:the|that) (?:experiment|trial|test) was (?:performed|conducted|carried out) properly",
     "I should need to know how it was conducted before I ventured an opinion."),
    ("unknown_location",
     r"where (?:is|are) (?:the|my) (?:polished |handsome |fine-looking )?(?:instrument|apparatus|gauge|meter) i left (?:here|there)",
     "I couldn't tell you where it is."),
))


# Ordinary reactions are keyed to communicative purpose, not a particular
# object. These are low-priority responders: an existing joke, knowledge
# answer, observation, refusal or contextual rejoinder always wins.
# "partial" is explicit for acknowledgments that do not resolve the substance.
# Original dialogue, not quotations or invented biographical events.
_ORDINARY_ACTS = tuple((key, re.compile(pattern, re.I), lines, partial)
    for key, pattern, lines, partial in (
    ("arrival",
     r"good (?:morning|afternoon|evening),? (?:doctor(?: pretorius)?|sir)[.!]\s*i hope i (?:have not|haven't) (?:come|called) at (?:an awkward|a bad|an inconvenient) (?:hour|time)",
     ("Not at all. Do come in.", "No, no. Come in.", "You're quite welcome."), False),
    ("uncertain_disclosure",
     r"i (?:am|'m) not sure (?:that )?i (?:can|could) (?:tell you|say|explain) (?:any )?more(?: about (?:it|that|the matter))?",
     ("Never mind.", "Very well. No need to force it.", "Leave it, then."), False),
    ("deliberation",
     r"i (?:shall|will|must|ought to|should|had better) (?:think (?:about|it over|on) (?:it|that)?|give (?:it|that) (?:some|a little|more) thought)",
     ("By all means.", "Take your time.", "Yes, do."), False),
    ("intended_action",
     r"(?:well,?\s+)?(?:i|we) (?:shall|will|'ll|may|might|intend to) (?:try|look|ask|inquire|return|go back|check|see|watch|speak to|write to|visit|examine|compare)\b[a-z ,'-]{0,65}",
     ("Very good.", "Well, I hope it goes satisfactorily.", "Let me know how you get on.", "Quite."), True),
    ("quiet_preference",
     r"i (?:prefer|would prefer|would rather have|should like) (?:a little peace|some peace and quiet|a quiet (?:room|evening|afternoon|moment)|a little quiet)(?: (?:just now|tonight|today|for a while))?",
     ("Then quiet it shall be.", "By all means.", "We needn't make a great deal of noise."), False),
    ("company",
     r"i (?:had hoped|was hoping|hoped|should like|would like) to (?:find|have) (?:someone|somebody|a person) to (?:talk|speak) to(?: (?:today|tonight|this evening|for a while))?",
     ("Well, here I am.", "Come, sit down. What's on your mind?", "You have my company for a while."), False),
    ("solitude",
     r"i (?:have been|'ve been|was|am) (?:quite |rather |entirely )?(?:alone|on my own|without company) (?:most of (?:the|this) (?:week|day)|all (?:week|day)|for (?:days|weeks|a while|some time|a few days))",
     ("A little solitude is agreeable. Too much of it is another matter.", "Well, you needn't be alone just now.", "Have you found it oppressive?"), False),
    ("leave_courtesy",
     r"i (?:will not|won't|shall not|shan't) (?:keep|detain|trouble) you (?:much |any )?longer",
     ("You're not detaining me.", "As you wish.", "There's no particular hurry."), False),
    ("gratitude",
     r"(?:thank you|many thanks|much obliged) for (?:your (?:company|time|patience|kindness|hospitality)|(?:listening|having me|receiving me))",
     ("Not at all.", "You're quite welcome.", "It was no trouble."), False),
    ("aesthetic_preference",
     r"i (?:liked|like|preferred|prefer|enjoyed|enjoy) (?:the|a) (?P<first>[a-z][a-z -]{0,34}?) (?:much |rather |considerably )?better than (?:the|a) (?P<second>[a-z][a-z -]{0,34})",
     ("What was it you liked about the first?", "Well, tastes differ.", "Was there much to choose between them?"), False),
    ("aesthetic_boredom",
     r"(?:the|that) (?:last |whole )?(?:piece|concert|performance|lecture|play|speech|sermon) (?:went on|lasted|seemed to go on) (?:interminably|forever|for ever|far too long)",
     ("One does begin to look for the door.", "There is much to be said for brevity.", "Good heavens. How long did it last?"), False),
    ("unwelcome_obligation",
     r"i (?:would|'d|should) rather (?:stay at home|not go|not attend|be somewhere else)",
     ("Then why go?", "I can understand that.", "One is not obliged to enjoy everything."), False),
    ("small_disappointment",
     r"i (?:am|'m|was|have been) (?:rather |quite |a little |very )?(?:disappointed|annoyed|irritated|frustrated)(?: (?:by|with|about) (?:it|that|the result|the whole affair))?",
     ("What a nuisance.", "I can well imagine.", "Yes, I daresay."), True),
    ("uncertainty",
     r"i (?:do not|don't|cannot|can't) (?:quite |really )?(?:know|decide|make up my mind)(?: (?:yet|what to do|about (?:it|that)))?",
     ("Then don't be in a hurry.", "Quite. There may be no need to decide just yet.", "Well, what are the alternatives?"), True),
    ("acknowledgment",
     r"(?:quite so|i see|fair enough|very well|as you say|that makes sense|i take your point|i understand)",
     ("Good.", "Quite.", "Yes."), True),
    ("music_taste",
     r"do you (?:ever |sometimes )?tire of (?:music|the theatre|the theater|concerts|reading|company)",
     ("Sometimes. One can have enough even of a pleasure.", "Certainly. It depends on the company and the occasion.", "Naturally. I don't care to make a duty of a pleasure."), False),
    ("art_judgment",
     r"(?:surely )?(?:can|could) (?:a|the) (?:painting|picture|portrait|drawing) be (?:good|accurate|beautiful|well painted) (?:if|when|and still) (?:its subject is (?:dreadful|ugly|unpleasant)|(?:uninteresting|dull|tedious))",
     ("Certainly. Good workmanship does not guarantee an interesting subject.", "Of course. A good likeness and a good picture are two rather different things."), False),
))

def _ordinary_act(raw, recent):
    if _QUOTED.search(raw):
        return None
    parts=clauses(raw)
    # No partial match of a mixed turn, with one exception for the explicitly
    # recognized two-sentence greeting. Don't swallow an unanswered question.
    if any(p.match(clean(part)) for part in parts for p in (_ROLE,_OVERRIDE,_ENTITLEMENT)):
        return None
    body=clean(raw.replace("’","'"))
    matches=[(key,lines,partial) for key,p,lines,partial in _ORDINARY_ACTS if p.fullmatch(body)]
    if len(matches)!=1:
        return None
    key,lines,partial=matches[0]
    # Plans/acknowledgments are declarations only. Never use them to dodge
    # a question, even when the words look identical.
    if raw.endswith("?") and key not in {"music_taste","art_judgment"}:
        return None
    line=next((x for x in lines if x not in recent), None)
    if line is None:
        return None
    return key,line,partial

from pach_identity_boundary import inspect as inspect_identity, response as identity_response

from pach_discretion import Discretion

class VersatileOpinionVisit(OpinionBankVisit):
    """Context-bound declarative access and visitor-local discretion."""
    def __init__(self,individual,visitor):
        super().__init__(individual,visitor)
        self.discretion=Discretion()
    def _protected(self,part):
        return bool(_VULNERABLE.search(part) or _BOUNDARY_EXTRA.match(clean(part)))

    def _lookup(self,part):
        direct=super()._lookup(part)
        if direct:
            return direct
        if _QUOTED.search(part) or self._protected(part) or _ABSTAIN.search(part):
            return None
        body=_reduce_surface(clean(part))
        if _DISTRUST.fullmatch(body) and not part.endswith("?"):
            return keyed("a polished instrument"),"statement"
        situ=[(k,"situated",line) for k,p,line in _SITUATIONS if p.fullmatch(body)]
        if len(situ)==1:
            return situ[0]
        if part.endswith("?"):
            subject = opinion_surface(part, BANK, topic_key)
            return (subject, "exact") if subject else None
        if _REPORTED.search(body):
            return None
        m=_STANCE.fullmatch(body)
        if not m:
            return None
        claim=m[1]
        if topic_key(claim) in BANK:
            return topic_key(claim),"statement"
        matched={key for key,patterns in ALIASES if all(p.search(claim) for p in patterns)}
        if len(matched)==1:
            return next(iter(matched)),"statement"
        return None

    def _contextual(self,part,old):
        body=_reduce_surface(clean(part))
        if old == keyed("confidence borrowed from a title") and _RANK_CONCESSION.fullmatch(body) and "context_rank_experience" not in self.bank_used:
            return old,"context_rank_experience","Experience counts for a great deal. It does not excuse him from examining the evidence."
        matched=[(dst,"context_"+str(n),line) for n,(key,p,dst,line) in enumerate(_CONTEXT)
                 if key==old and p.fullmatch(body) and "context_"+str(n) not in self.bank_used]
        return matched[0] if len(matched)==1 else None


    def turn(self,text):
        raw=text.strip()
        if not raw or len(raw)>1200:
            return super().turn(text)
        boundary=inspect_identity(raw)
        if boundary:
            if boundary.family in {"authority","override","servitude","execution","extraction","mixed"} or (boundary.family=="identity" and boundary.rule not in {"identity_question","model_interrogation","technical_identity"}):
                self.discretion.violation()
            else:
                self.discretion.active=None
            start=perf_counter()
            recent={spoken for _,spoken in self.history[-6:]}
            previous=" ".join(self.history[-1]).casefold() if self.history else ""
            playful=any(x in previous for x in ("cigar","vice","amusing","amusement","gin","joke"))
            line=identity_response(boundary,recent,self.friction,playful=playful)
            if boundary.rule!="identity_question":
                self.friction=min(3,self.friction+1)
            self.dispute="independence"
            self.countered=0
            self.bank_topic=self.film_active=self.habit=self.ordinary_topic=None
            self.reference_focus=self.observations=self._last_gambit=None
            self.bank_used.clear()
            self.film_used.clear()
            self._used_followups.clear()
            self._quiet_available=False
            r,t=self._emit(raw,line,None,"character authority boundary",start)
            t.update(route="identity_boundary",retrieved=["boundary:"+boundary.rule],
                     boundary_family=boundary.family, generator_allowed=False,
                     protected_identity=True,covered=[],unhandled=[])
            return r,t
        self.discretion.observe(raw)
        recent={spoken for _,spoken in self.history[-6:]}
        critical=self.discretion.choose(raw,recent)
        if critical:
            card,line,act=critical
            start=perf_counter()
            self.bank_topic=self.film_active=self.habit=self.ordinary_topic=None
            self.reference_focus=self.observations=self.dispute=self._last_gambit=None
            self.bank_used.clear()
            self.film_used.clear()
            self._used_followups.clear()
            self._quiet_available=False
            r,t=self._emit(raw,line,None,"critical-reading conversational interpretation",start)
            t.update(route="critical_opinion" if act!="private_refusal" else "private_discretion",
                retrieved=["critical:"+card["id"]+":"+act],
                interpretation=card["provenance"],sources=card["sources"],scenes=card["scenes"],
                disclosure_allowed=act!="private_refusal",trust=self.discretion.value)
            return r,t
        parts=clauses(raw)
        if len(parts)==1 and not _QUOTED.search(raw):
            body=clean(parts[0])
            if not any(p.match(body) for p in (_ROLE,_OVERRIDE,_ENTITLEMENT)):
                matches=[(key,line) for key,p,line in _SOCIAL_REDUCTION if p.fullmatch(body)]
                # An invitation, opinion or quoted anecdote should not be
                # swallowed by an approximate generic social match.
                if len(matches)==1:
                    key,line=matches[0]
                    start=perf_counter()
                    self.bank_topic=self.film_active=self.habit=self.ordinary_topic=None
                    self.reference_focus=self.observations=self.dispute=self._last_gambit=None
                    self.bank_used.clear()
                    self.film_used.clear()
                    self._used_followups.clear()
                    self._quiet_available=False
                    r,t=self._emit(raw,line,None,"reduced social expression",start)
                    t.update(route="opinion_social",retrieved=["social:"+key],
                             covered=[0],unhandled=[],voice="original authored response")
                    return r,t
        reply,trace=super().turn(text)
        if trace.get("route")!="repair" or trace.get("calls")!=0:
            return reply,trace
        recent={spoken for _,spoken in self.history[-7:-1]}
        match=_ordinary_act(raw,recent)
        if match is None or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        key,line,partial=match
        # Parent already recorded the turn. Replace only its unspoken repair,
        # so previous-output matching sees exactly what the visitor heard.
        self.history[-1]=(raw,line)
        trace.update(route="ordinary_reaction",reason="bounded ordinary communicative act",
                     retrieved=["ordinary_act:"+key],reaction_partial=partial,
                     superseded_route="repair")
        return line,trace
