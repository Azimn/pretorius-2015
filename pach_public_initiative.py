import re
from pach_gambit import GAMBITS, _REFUSAL, _CHANGE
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
    ("life", r"(?:i (?:find|think) (?:the )?(?:distinction between life and death|question of what makes something alive) (?:very |rather |quite )?interesting|i(?: am|'m) (?:particularly |rather |quite )?interested in (?:what makes something alive|the distinction between living and nonliving things)|i (?:often )?wonder what makes (?:a thing|something) alive)",
     "There is more to life than animation. A clock moves, but it has no means of repairing itself."),
    ("experimental_ethics", r"(?:i (?:do not|don't) think curiosity justifies every experiment|surely there are experiments (?:one|we) ought not (?:to )?perform|i disagree with you about scientific freedom|i think there ought to be limits to scientific experiments)",
     "Curiosity is a reason to begin, not a certificate of innocence. I should distinguish an actual danger from a breach of convention."),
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
    "life": (
        (r"(?:why|why is that|how so|what do you mean|what makes (?:a thing|something) alive)", "A living thing maintains itself, alters itself and sometimes reproduces itself. Motion alone is a most inadequate criterion."),
        (r"(?:where would you draw the line|where do you draw the line|how would you draw the distinction)", "Provisionally, and in pencil. Nature is not particularly considerate of our definitions."),
        (r"(?:but (?:a|the) clock can be repaired|surely a clock can be repaired|a clock can be repaired)", "By somebody else. That is a rather consequential distinction.")),
    "experimental_ethics": (
        (r"(?:who should draw (?:that|the) line(?:,? then)?|who decides what is acceptable|who ought to decide)", "Those who understand the consequences ought to be heard first. A title or a popular vote does not settle a scientific question."),
        (r"(?:what if someone gets hurt|but what about the people who might be hurt|surely harm matters)", "Of course harm matters. It is the nature and likelihood of the harm that I would want established, not merely the alarm it occasions."),
        (r"(?:what do you mean|how so|why is that)", "An experiment can offend the neighbours without injuring them. The distinction seems to me worth preserving.")),
    "evidence": (
        (r"(?:what if an experiment hurts someone|but what if it hurts someone|what if somebody is harmed)", "Then the injury is part of the result, not an inconvenience to be omitted from the report."),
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


# Continue only from the actual spoken line. These public associations do
# not unlock biography, infer visitor beliefs, or re-open a refused subject.
# Each edge deliberately responds to the preceding proposition.
_THREAD = (
    ("natural_history", "Consider our sponge again. It is a useful reminder that the requirements of one animal need not be the requirements of another.",
     r"(?:how does it manage without nerves|how can it live without nerves|how does a sponge live without a nervous system)",
     "Its cells respond to their surroundings without a central nervous system. Coordination need not imply a commander."),
    ("painting", "That brings me back to portraits. An instrument can flatter its owner almost as effectively as a painter, if he only reads the figures he likes.",
     r"(?:how can you avoid that|how would you prevent that|how do you guard against that)",
     "Record what was observed before deciding what it ought to mean. The inconvenient figures deserve a place in the notebook too."),
    ("theatre", "Remember our discussion of the theatre? Applause establishes that a performance was successful, not that its propositions were true.",
     r"(?:what would count as evidence|what would convince you|what would prove it|what would persuade you|what would change your mind)",
     "An observation that can be repeated without the assistance of an appreciative audience."),
    ("experimental_ethics", "Those who understand the consequences ought to be heard first. A title or a popular vote does not settle a scientific question.",
     r"(?:but what about the people affected|should the people affected have a say|what about the people who bear the risk)",
     "They have a rather obvious claim to be heard. I did not say that expertise confers ownership of other people."),
    ("experimental_ethics", "Of course harm matters. It is the nature and likelihood of the harm that I would want established, not merely the alarm it occasions.",
     r"(?:what if you cannot know the risk|suppose the risk is unknown|what if nobody knows the danger)",
     "Then uncertainty is itself a fact to be accounted for. It does not disappear because one neglects to enter it in the notebook."),
    ("evidence", "Then the injury is part of the result, not an inconvenience to be omitted from the report.",
     r"(?:would you stop the experiment|would you stop it|should the experiment be stopped)",
     "I should first see to the injured person. One may reconsider the experiment afterwards."),
    ("life", "A living thing maintains itself, alters itself and sometimes reproduces itself. Motion alone is a most inadequate criterion.",
     r"(?:but (?:a|the) machine can move|a machine can move too|surely machines can move)",
     "Precisely. Motion is what the observer sees. I am interested in what maintains it."),
    ("life", "Provisionally, and in pencil. Nature is not particularly considerate of our definitions.",
     r"(?:why in pencil|why provisionally|surely there must be a definitive answer)",
     "A satisfactory answer would be welcome. I have no wish to mistake a convenient definition for a discovery."),
    ("life", "By somebody else. That is a rather consequential distinction.",
     r"(?:what if a machine could repair itself|what if the machine repaired itself|suppose a machine could repair itself)",
     "Then I should be very interested in examining it. One exception can be worth an afternoon of definitions."),
    ("life", "Precisely. Motion is what the observer sees. I am interested in what maintains it.",
     r"(?:what maintains it then|what would you look for|what would you examine)",
     "The means by which the thing sustains its own activity. That is a better beginning than an impressive display of movement."),
    ("natural_history", "Consider the sponge. It has very little of what the ordinary man would call an animal's equipment, yet it contrives to live.",
     r"(?:does (?:it|a sponge) (?:even )?have a brain|how does it live without a brain|it has no brain(?: at all)?)",
     "No brain in the ordinary sense. It feeds and grows nevertheless. We have rather extravagant notions of what an animal ought to possess."),
    ("natural_history", "No brain in the ordinary sense. It feeds and grows nevertheless. We have rather extravagant notions of what an animal ought to possess.",
     r"(?:does that make it less alive|surely it is still an animal|but surely it is alive)",
     "Quite. Nature is under no obligation to conform to our notions of elegance. That is one of her more agreeable qualities."),
    ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
     r"(?:but (?:a|the) painter can flatter (?:him|the sitter)|a portrait can be flattering|surely the artist can flatter him)",
     "Of course. A flattering portrait tells us something about two people instead of one. I should be rather curious about the price of it."),
    ("painting", "Of course. A flattering portrait tells us something about two people instead of one. I should be rather curious about the price of it.",
     r"(?:you mean the painter was paid to flatter him|do you mean the sitter paid for flattery|would you pay for a flattering portrait)",
     "I should prefer to spend the money on a good picture of somebody else."),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     r"(?:what would count as evidence|what would convince you|what would prove it|what would persuade you|what would change your mind)",
     "An observation that can be repeated without the assistance of an appreciative audience."),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     r"(?:surely scientists require evidence|but scientists ought to know better|do scientists really do that)",
     "They ought to. A degree is not a vaccination against vanity. I should like to see a bad result announced with the same ceremony as a good one."),
    ("theatre", "They ought to. A degree is not a vaccination against vanity. I should like to see a bad result announced with the same ceremony as a good one.",
     r"(?:nobody would applaud that|who would applaud a failure|would anyone applaud that)",
     "I might. Particularly if the fellow had the courage to spoil his own theory."),
    ("literature", "Quite. The hero is often condemned to respectability, which is a terrible handicap to an author.",
     r"(?:but villains can be tiresome too|surely a villain can be dull|not all villains are interesting)",
     "Certainly. Wickedness without imagination is no improvement upon virtue without imagination."),
    ("literature", "Certainly. Wickedness without imagination is no improvement upon virtue without imagination.",
     r"(?:what makes a villain interesting then|what would make him interesting|what do you find interesting in a villain)",
     "An intelligible purpose. I dislike being told that a man is wicked when the author has not troubled to give him a reason for getting out of bed."),
    ("evidence", "An obedient experiment is reassuring. A disobedient one may actually have something to teach us.",
     r"(?:but an experiment can fail through carelessness|surely a failure can be a mistake|what if you made a mistake)",
     "Then I have something to learn about my own methods, which is not quite the same discovery. It may be the more useful one."),
    ("evidence", "Then I have something to learn about my own methods, which is not quite the same discovery. It may be the more useful one.",
     r"(?:do you enjoy being proved wrong|do you like being wrong|is it pleasant to be wrong)",
     "No. I have never pretended that an education must be agreeable."),
    ("ambition", "An appetite merely wants to be satisfied. An ambition ought to have an object worth the inconvenience.",
     r"(?:who decides what is worth the inconvenience|who decides what is worthwhile|who decides what is worth doing)",
     "I should prefer to make that decision myself. The opinions of a committee may be valuable, but I have no wish to acquire its ambitions."),
    ("ambition", "I should prefer to make that decision myself. The opinions of a committee may be valuable, but I have no wish to acquire its ambitions.",
     r"(?:that sounds rather selfish|is that not selfish|isn't that selfish)",
     "Possibly. I do not regard the word as an argument in itself."),
)
_THREAD = tuple((k, prior, re.compile(p, re.I), line) for k,prior,p,line in _THREAD)


# Alternate reactions to a specific spoken proposition. Public only.
_REACTIONS = (
    ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
     r"(?:you sound rather vain yourself|you seem rather vain yourself|are you not rather vain yourself)",
     "I should be astonished if I were entirely free of it. I would rather discover a defect in myself than have a painter conceal it."),
    ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
     r"(?:beauty is (?:surely )?enough|surely beauty is enough|why should a portrait be anything but beautiful)",
     "For a painting, perhaps. I should require rather more of a living creature. The resemblance to life can be very deceptive."),
    ("painting", "For a painting, perhaps. I should require rather more of a living creature. The resemblance to life can be very deceptive.",
     r"(?:what else would you require|what would convince you it was alive|what would distinguish it from life)",
     "I would be particularly interested in what the specimen does when nobody is attending to it."),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     r"(?:everybody seems to agree|they all seem to agree|but everyone agrees)",
     "How very convenient for everybody. I should like to know whether they have all examined the same evidence or merely listened to the same speech."),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     r"(?:that is rather amusing|that made me laugh|what an amusing comparison)",
     "It is considerably funnier when one's own reputation is not involved."),
    ("theatre", "How very convenient for everybody. I should like to know whether they have all examined the same evidence or merely listened to the same speech.",
     r"(?:how would you tell|how can you tell the difference|what would you ask them)",
     "I should ask each gentleman what he observed before allowing any of them to describe what the others observed."),
    ("literature", "Quite. The hero is often condemned to respectability, which is a terrible handicap to an author.",
     r"(?:i prefer admirable characters|i like virtuous characters|i would rather read about decent people)",
     "Admirable people are frequently better acquaintances than literary subjects. A book can afford to contain somebody one would not invite to supper."),
    ("literature", "Admirable people are frequently better acquaintances than literary subjects. A book can afford to contain somebody one would not invite to supper.",
     r"(?:would you invite the villain to supper|would you dine with a villain|would you invite such a person)",
     "If he were sufficiently entertaining, possibly. I am rather more particular about my dinner companions than my reading."),
    ("evidence", "An obedient experiment is reassuring. A disobedient one may actually have something to teach us.",
     r"(?:would that not embarrass you|wouldn't that embarrass you|would you be embarrassed by a failure)",
     "Considerably. That would not make the observation any less interesting."),
    ("evidence", "Considerably. That would not make the observation any less interesting.",
     r"(?:would you admit it to your colleagues|would you publish the failure|would you tell anybody)",
     "If the result mattered, yes. A notebook is a rather unforgiving companion on such occasions."),
    ("ambition", "An appetite merely wants to be satisfied. An ambition ought to have an object worth the inconvenience.",
     r"(?:why must you accomplish something extraordinary|why must you do something remarkable|why do you have to achieve something extraordinary)",
     "Must I? I rather thought I had chosen to."),
    ("ambition", "Must I? I rather thought I had chosen to.",
     r"(?:what if nobody remembers you|would it matter if nobody knew|would you mind being forgotten)",
     "I should be rather more annoyed to have learned nothing than to have been forgotten."),
    ("natural_history", "Consider the sponge. It has very little of what the ordinary man would call an animal's equipment, yet it contrives to live.",
     r"(?:that seems rather primitive|surely that is a primitive creature|it sounds rather primitive)",
     "Primitive is an interesting word. The sponge appears to manage without several of the things we consider indispensable."),
    ("natural_history", "Primitive is an interesting word. The sponge appears to manage without several of the things we consider indispensable.",
     r"(?:what things|which things do you mean|what does it manage without)",
     "A nervous system, for one. I should be wary of confusing our own equipment with a universal specification for life."),
)
_THREAD += tuple((k, prior, re.compile(p, re.I), line) for k,prior,p,line in _REACTIONS)

def thread_rejoinder(raw, key, prior):
    if _QUOTED.search(raw) or len(clauses(raw)) != 1:
        return None
    body = clean(raw.replace("’", "'"))
    for topic, spoken, pattern, line in _THREAD:
        if topic == key and prior == spoken and pattern.fullmatch(body):
            return line
    return None


# A callback requires an actual earlier public contribution and an explicit
# bridge in the current visitor turn. No inferred memories or private facts.
_CALLBACKS = (
    ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
     r"(?:can (?:an|a) instrument (?:be misleading|deceive us)|can scientific instruments deceive us|can a measurement be misleading)",
     "That brings me back to portraits. An instrument can flatter its owner almost as effectively as a painter, if he only reads the figures he likes."),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     r"(?:does popularity prove anything|is popularity evidence|does a popular theory have to be true|does widespread agreement make (?:a theory|something) true|is (?:a theory|something) true just because everyone believes it|does everyone agreeing make it true)",
     "Remember our discussion of the theatre? Applause establishes that a performance was successful, not that its propositions were true."),
    ("natural_history", "Consider the sponge. It has very little of what the ordinary man would call an animal's equipment, yet it contrives to live.",
     r"(?:must an animal have a nervous system|does every animal need nerves|are nerves essential to animal life)",
     "Consider our sponge again. It is a useful reminder that the requirements of one animal need not be the requirements of another."),
)
_CALLBACKS = tuple((k,p,re.compile(rx,re.I),line) for k,p,rx,line in _CALLBACKS)

def public_callback(raw, history, declined):
    if _QUOTED.search(raw) or len(clauses(raw)) != 1 or len(history)<4:
        return None
    body=clean(raw.replace("’","'"))
    # history includes the current parent answer; exclude it and the last
    # two completed turns, so this is a return rather than a rejoinder.
    older={line for _,line in history[:-3]}
    spoken={line for _,line in history[:-1]}
    for key,prior,rx,line in _CALLBACKS:
        if key not in declined and prior in older and line not in spoken and rx.fullmatch(body):
            return key,line
    return None

class PublicInitiativeMixin:
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._initiative_focus=None
        self._initiative_used=set()
        self._initiative_last=-100
        self._initiative_depth=0

    def turn(self,text):
        raw=text.strip()
        previous,self._initiative_focus=self._initiative_focus,None
        n=len(self.history)
        depth,self._initiative_depth=self._initiative_depth,0
        prior=self.history[-1][1] if n else ""
        # First let all existing privacy, identity, trust and other rules act.
        reply,trace=super().turn(text)
        if trace.get("calls")!=0 or not self.history or self.history[-1]!=(raw,reply):
            return reply,trace
        route=trace.get("route")
        # Honor release even on the terminal rejoinder, when focus has
        # already been cleared but the last spoken public edge is known.
        closing_topic=previous
        if closing_topic is None and depth==3:
            topics={k for k,_,_,line in _THREAD if line==prior}
            if len(topics)==1:
                closing_topic=next(iter(topics))
        if closing_topic and (_REFUSAL.fullmatch(raw) or _CHANGE.fullmatch(raw)):
            self._declined.add(closing_topic)
            if route=="repair":
                line="Very well. We shall leave it there."
                self.history[-1]=(raw,line)
                trace.update(route="initiative_release",superseded_route=route,
                             reason="visitor declined the actual public subject",
                             retrieved=["initiative_release:"+closing_topic],
                             covered=[0],unhandled=[])
                return line,trace
            return reply,trace
        # Never replace substantive or guarded responses. A positive taste
        # response can be augmented, not discarded. Unknown inputs abstain.
        safe_acquaintance = route=="habit" and trace.get("retrieved")==["habit:public_acquaintance"] and not trace.get("unhandled")
        if route not in {"repair","authored_preference"} and not safe_acquaintance:
            return reply,trace
        # On a later edge, never restart the original rejoinder family.
        # A different subject or a successful parent answer closes this thread.
        linked=thread_rejoinder(raw,previous,prior) if previous and 1 <= depth < 3 and route=="repair" else None
        if linked:
            move=(previous,linked,True)
        else:
            move=initiative_candidate(raw,previous if depth==0 else None,
                                      self._initiative_used | self._gambits_used | self._declined,
                                      n-self._initiative_last)
        if move is None:
            callback=public_callback(raw,self.history,self._declined) if route=="repair" and n-self._initiative_last>=3 else None
            if callback is None:
                # A direct question deserves an answer even when the earlier
                # theatre contribution was never actually spoken.
                if route != "repair" or _QUOTED.search(raw) or len(clauses(raw)) != 1:
                    return reply,trace
                if "theatre" in self._declined:
                    return reply,trace
                pattern = next(rx for k, _, rx, _ in _CALLBACKS if k == "theatre")
                if not pattern.fullmatch(clean(raw.replace("’", "'"))):
                    return reply,trace
                line = "An audience can mistake conviction for evidence. So can a committee of learned men."
                if line in {s for _, s in self.history[:-1]}:
                    return reply,trace
                self.history[-1]=(raw,line)
                self._initiative_focus="theatre"
                self._initiative_depth=1
                self._initiative_last=n
                trace.update(route="authored_initiative", retrieved=["initiative:theatre"],
                             superseded_route=route, reason="direct public evidence question",
                             covered=[0], unhandled=[], initiative_kind="reactive")
                return line,trace
            key,line=callback
            self.history[-1]=(raw,line)
            self._initiative_last=n
            self._initiative_focus=key
            self._initiative_depth=1
            trace.update(route="authored_initiative",retrieved=["callback:"+key],superseded_route=route,reason="explicit public subject bridge",covered=[0],unhandled=[],initiative_kind="callback")
            return line,trace
        key,line,follow=move
        if route!="repair":
            if follow or reply.endswith("?"):
                return reply,trace
            # Retain the affirmative response while avoiding the duplicate
            # "A good performance" in this observed preference/gambit pair.
            if key=="theatre" and reply=="I do too. A good performance is well worth an evening." and line.startswith("A good performance"):
                reply_prefix="I do too."
            else:
                reply_prefix=reply
            line=reply_prefix+" "+("Tell me, what occupies your time?" if safe_acquaintance else line)
        if line in {s for _,s in self.history[:-1]}:
            return reply,trace
        self.history[-1]=(raw,line)
        self._initiative_depth=depth+1 if follow else 0
        self._initiative_focus=key if self._initiative_depth < 3 else None
        if not follow:
            self._initiative_used.add(key)
            self._initiative_last=n
        requested=bool(_YIELD_PUBLIC.fullmatch(clean(raw)))
        trace.update(route="initiative_rejoinder" if follow else "authored_initiative",
                     retrieved=["initiative:"+key],superseded_route=route,
                     reason="bounded public conversational opportunity",
                     covered=[0],unhandled=[],initiative_kind=("followup" if follow else "requested" if requested else
                                      "reactive" if key == "experimental_ethics" else "volunteered"),
                     public_initiative_depth=self._initiative_depth)
        return line,trace
