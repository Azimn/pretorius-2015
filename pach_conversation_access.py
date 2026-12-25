"""Bounded conversational access for the unified offline visit.

Only replaces an unspoken, zero-call repair. No changes to successful
parent routes, trust gates, or persistent knowledge. Patterns are original
development material, not film quotations.
"""
import re
from pach_identity_boundary import inspect as inspect_identity, qualified_taste
from pach_observation import _QUOTED
from pach_habits import clauses
from pach_social_intents import social_intent
from pach_commons import recover, resumed_topic, clarify_public_question, turn_signal
from pach_opinions500 import BANK, topic_key

def normal(text):
    body = re.sub(r"\s+", " ", text.casefold().replace("’", "'")).strip(" .?!")
    for contraction, expansion in (("i'm", "i am"), ("i've", "i have"), ("you're", "you are"), ("we're", "we are"), ("they're", "they are")):
        body = re.sub(r"\b" + re.escape(contraction) + r"\b", expansion, body)
    body = re.sub(r"^(?:(?:ah|well|oh|surely|pray|then|perhaps|i only wondered whether|i was wondering whether|i wondered if)[, ]+)+", "", body)
    body = re.sub(r",\s*(?:doctor|professor)(?: pretorius)?$", "", body)
    return body.strip(" ,")

def rule(key, topic, pattern, *lines):
    return key, topic, re.compile(pattern), lines

OPEN = (
    # Name a preference without assuming what is in the pot.
    rule("cup_offer", "tea", r"(?:(?:shall|may|can) i (?:pour|get|bring|make) you|would you (?:care for|like)) a cup",
         "Tea, if you have it, thank you.",
         "A cup of tea would be very welcome."),
    rule("company", "company", r"(?:(?:do|don't) you (?:get|have|receive|see) (?:much|many|any|a lot of) (?:company|visitors|callers|guests)(?: (?:up|round|around) here)?|(?:how often do )?people (?:come to )?visit you(?: (?:very often|often|here))?|how often do you (?:have|receive|see) (?:visitors|guests|callers)|do you (?:live|spend much time) alone)",
         "Not a great deal. Most people who come here want something of me. Are you in the habit of calling upon strangers?",
         "Rather less than one might suppose. I am not altogether sorry about it."),
    rule("leisure", "theatre", r"(?:what do you do (?:for pleasure|for amusement|in your spare time|when you aren't working|when you are not working)|how do you (?:amuse yourself|spend your evenings|relax)|what (?:are your hobbies|interests you besides science))",
         "I read, when the work permits. Sometimes I go to the theatre. What sort of entertainment do you favour?",
         "A book, a tolerable play, a little quiet. My work is not the only thing in the world."),
    rule("play", "theatre", r"(?:(?:could|can|would) you (?:recommend|suggest) (?:a|any) (?:play|plays)|what (?:play|plays) (?:would you recommend|do you like)|have you seen (?:any|a) good (?:play|plays)(?: lately)?)",
         "I should recommend Wilde's An Ideal Husband. A very amusing examination of respectable people and their secrets. Have you seen it?",
         "I have a weakness for a play in which the respectable characters are the least respectable people on the stage."),
    rule("gin", "gin", r"(?:(?:would|do) you (?:care for|like|want|fancy) (?:a little|some|a glass of|a drop of) gin|(?:may|can|shall) i offer you (?:a little|some|a glass of) gin)(?:[.!?;,] i (?:brought|have brought|have) (?:a|the) bottle(?: with me)?)?",
         "A little gin would be agreeable, thank you.",
         "Yes, thank you. Only a little."),
    rule("grief", "grief", r"(?:i (?:have been|'ve been|am|'m|was) [^?!]{0,100} (?:since|after|because) my (?:brother|sister|father|mother|wife|husband|son|daughter|friend|partner) (?:died|passed away|was killed)(?: [^?!]{1,70})?|i (?:have |'ve )?lost my (?:brother|sister|father|mother|wife|husband|son|daughter|friend|partner)(?: [^?!]{1,60})?|my (?:brother|sister|father|mother|wife|husband|son|daughter|friend|partner) (?:died|passed away)(?: [^?!]{1,60})?)",
         "I am sorry to hear it. You must have found the house rather different afterwards.",
         "A death leaves an extraordinary absence. You needn't explain yourself to me."),
    rule("science_purpose", "life", r"(?:what are you (?:trying|hoping|attempting) to (?:discover|prove|find out|learn|achieve)|what (?:is the object of your work|do you hope to accomplish|are you working towards)|what drives your research)",
         "Life itself. We can describe the machinery of a living thing remarkably well, but that is not the same as knowing how it comes to live.",
         "I am interested in the creation of life, not merely in keeping existing specimens alive."),
    rule("life_definition", "life", r"(?:what (?:do you think|would you say) life is|what is life(?: to you)?|how (?:do|would) you define life|what makes (?:a thing|something|an organism) alive|what does it mean to be alive)",
         "A living thing maintains itself, alters itself and sometimes reproduces itself. Motion alone is a most inadequate criterion. What would satisfy you?",
         "There is more to life than animation. A clock moves, but it has no means of repairing itself."),
    rule("clock", "life", r"(?:(?:there is|there must be|is there|isn't there|there's) a difference between (?:something alive|a living thing|life) and (?:a|the) (?:clock|machine)(?: that (?:merely |only |just )?moves)?|(?:a|the) (?:clock|machine) (?:can move|moves) but (?:it )?(?:is not|isn't) alive|why (?:isn't|is not) a clock alive)",
         "Precisely. The clock's activity is imposed upon it. The organism sustains a great deal of its own activity. That difference interests me more than its appearance.",
         "A clock doesn't grow or mend itself. But one must be careful about making any single property the test of life."),
    rule("introduction", "visitor", r"(?:(?:my name is|you may call me) (?:mr\.? |mrs\.? |miss |ms\.? )?|(?:i am|i'm) (?:mr\.? |mrs\.? |miss |ms\.? ))[a-z][a-z '-]{1,35}(?:,? (?:a|an) (?:bookseller|teacher|merchant|physician|artist|student))?",
         "How do you do? What brings you to this part of the country?",
         "Delighted. Have you come far?"),
    rule("occupation", "visitor", r"i (?:am|'m|work as) (?:a|an) (?:bookseller|teacher|merchant|physician|artist|student|librarian|printer|journalist)",
         "Indeed? Do you find the work congenial?",
         "And how did you come to take up that occupation?"),
)
FOLLOW = (
    rule("gin_neat", "gin", r"(?:(?:do|would) you (?:take|have|prefer|drink|like) (?:it|yours) (?:neat|straight|without water)|(?:neat|straight|without water)(?:,? then)?)",
         "A little water, if you please. Not so much that one forgets what one is drinking.",
         "Usually with a little water."),
    rule("gin_water", "gin", r"(?:with (?:a little |some )?water(?:,? perhaps)?|(?:a little |some )?water(?:,? then)?|shall i (?:add|put in) (?:a little |some )?water)",
         "Yes, that will do nicely. Thank you.",
         "Just a little, if you please."),
    rule("grief_apology", "grief", r"(?:i beg your pardon|i(?:'m| am) sorry)(?:[.!;,] (?:i )?(?:didn't|did not) (?:come here to complain|mean to (?:complain|burden you|upset you|bring it up)))?",
         "There is no need to apologise. We needn't discuss it further if you would prefer not to.",
         "Please, don't apologise. It is hardly an unreasonable thing to mention."),
    rule("theatre_recommend", "theatre", r"(?:(?:then )?(?:perhaps )?(?:you could|you might|could you|would you) (?:recommend|suggest) (?:a|any) (?:play|plays|one)|which (?:one|play)(?: would you recommend)?|what would you recommend)",
         "An Ideal Husband, if Wilde is to your taste. His respectable people are quite wonderfully compromised. Have you seen it?",
         "A good comedy of manners, perhaps. I find respectability a particularly fruitful subject for satire."),
    rule("theatre_seen", "theatre", r"(?:no(?:,? i (?:haven't|have not))?|not yet|i (?:haven't|have not) seen it(?: yet)?)",
         "Then I won't spoil it for you. Do you go to the theatre often?",
         "It is worth an evening, I think."),
    rule("company_clarify", "company", r"(?:i (?:only |just )?(?:meant|wondered|wanted to know) (?:whether|if) (?:people|anyone) (?:come to |ever )?(?:visit|call on) you(?: (?:very )?often)?|(?:visitors|callers|guests),? i mean)",
         "Not often. The occasional visitor is quite welcome, however.",
         "A few acquaintances call from time to time. The laboratory rather discourages casual visits."),
)
# Recover the subject only from what the doctor actually said. Never infer
# an offer, disclosure, or topic from an unmatched visitor utterance alone.
FOCUS = (
    ("gin", re.compile(r"\bgin\b", re.I)),
    ("theatre", re.compile(r"\b(?:theatre|theater|play|performance)\b", re.I)),
    ("company", re.compile(r"\b(?:visitors|callers|company|acquaintances)\b", re.I)),
    ("tea", re.compile(r"\btea\b", re.I)),
    ("books", re.compile(r"\b(?:books|novels|fiction|hoffmann|bookshop|reading)\b", re.I)),
    ("music", re.compile(r"\b(?:music|musicians|violin|piano)\b", re.I)),
    ("art", re.compile(r"\b(?:painting|portrait|brush|draw)\b", re.I)),
    ("garden", re.compile(r"\b(?:flowers|plants|garden|roses)\b", re.I)),
    ("journey", re.compile(r"\b(?:journey|walked far|road)\b", re.I)),
    ("grief", re.compile(r"\b(?:death|bereavement|loss of your|sorry to hear of your loss)\b", re.I)),
    ("life", re.compile(r"\b(?:life|living thing|organism|creature|alive)\b", re.I)),
    ("science", re.compile(r"\b(?:experiment|apparatus|instruments)\b", re.I)),
)

from pach_everyday_packets import build, PREVIOUS
from pach_social_continuations import continuation as social_continuation
from pach_reviewed_packets import packet_reply
from pach_turn_followthrough import reading_reply, taste_reply, independent_moves
from delivered_edges import EDGES, capture, reachable

EXTRA_OPEN, EXTRA_FOLLOW = build(rule)
COMPANY_CLARIFY = FOLLOW[-1]
OPEN += EXTRA_OPEN
FOLLOW += EXTRA_FOLLOW
_RULES_BY_KEY = {r[0]: r for r in OPEN + FOLLOW}

# Explicit statements carry their own referent even when a previous
# authored answer did not preserve the corresponding topic.
_SELF_CONTAINED = {
    "journey_bad": re.compile(r"the journey was (?:rather |quite |very )?(?:unpleasant|long|rough|tiring|cold)"),
    "journey_good": re.compile(r"the journey was (?:rather |quite |very )?(?:pleasant|agreeable|easy|uneventful)"),
    "play_instrument": re.compile(r"i (?:play|used to play|am learning to play) (?:the )?(?:piano|violin|cello|flute|organ|clarinet|guitar)"),
    "science_repeat": re.compile(r"(?:why (?:repeat|replicate) an experiment|is one successful experiment enough|what if nobody else can repeat it)"),
    "science_accident": re.compile(r"(?:can accidents lead to (?:discoveries|discovery)|do you believe in accidental discoveries|what about chance in science)"),
    "science_notebook": re.compile(r"(?:do you (?:keep|write in) (?:a notebook|a journal|laboratory notes)|why keep notes|what do you put in your notebook)"),
    "science_patience": re.compile(r"(?:does science require patience)"),
    "science_boredom": re.compile(r"(?:is laboratory work boring|do you (?:ever )?get bored (?:with your work|in the laboratory)|does your work become tedious)"),
    "shop": re.compile(r"i (?:sell|deal in|trade in|specialise in|specialize in) (?:old |secondhand |second-hand |rare |antiquarian )?books"),
}
def choose(raw, topic, recent):
    if _QUOTED.search(raw) or inspect_identity(raw):
        return None
    body = normal(raw)
    # Contextual fragments never match without the preceding subject.
    candidates = [r for r in FOLLOW if PREVIOUS.get(r[0], r[1]) == topic and r[2].fullmatch(body)]
    if not candidates:
        candidates = [r for r in OPEN if r[2].fullmatch(body)]
    if not candidates:
        candidates = [r for r in FOLLOW if r[0] in _SELF_CONTAINED and
                      _SELF_CONTAINED[r[0]].fullmatch(body) and r[2].fullmatch(body)]
    if len(candidates) != 1:
        return None
    key, target, _, lines = candidates[0]
    line = next((s for s in lines if s not in recent), None)
    return (key, target, line) if line else None

# Bare answers are licensed by what the Doctor actually asked, not merely
# by a topic label. Explicit new statements do not require such a question.
_BARE = re.compile(r"(?:yes|no)(?:,? i (?:have|haven't|have not|do|don't|do not))?|not (?:yet|at all|very well|particularly|really|very|always)", re.I)
_ANSWER_CUES = {
    "theatre_seen": r"\bhave you seen\b",
    "book_read": r"\bhave you read\b",
    "journey_good": r"\b(?:was the journey|was the road)\b",
    "journey_bad": r"\b(?:was the journey|was the road)\b",
    "music_no": r"\bdo you play\b",
    "garden_result": r"\bdo they prosper\b",
}

def answer_licensed(key, raw, previous_reply):
    if not _BARE.fullmatch(normal(raw)):
        return True
    cue = _ANSWER_CUES.get(key)
    return cue is None or bool(re.search(cue, previous_reply, re.I))

# A question volunteered during a genuine repair buys one chance to pick
# up the visitor's answer. Do not infer a book from a passing mention.
_READING_PROMPT = re.compile(r"\b(?:do you read much|what (?:do you ordinarily|do you like to) read)\?", re.I)
_READING_REPLY = re.compile(
    r"(?:(?:for pleasure,? )?i (?:read|like reading|prefer reading)(?: (?:mostly|chiefly))? |"
    r"(?:mostly|chiefly|principally|usually) )?"
    r"(?P<kind>detective stories|mysteries|mystery novels|ghost stories|poetry|poems|"
    r"scripts|plays|stage directions|exhibition catalogues|exhibition catalogs|"
    r"catalogues|catalogs)(?:,? (?:if i can stay awake|for pleasure|for a living|at the moment))?",
    re.I,
)
_READING_NO = re.compile(r"(?:not much|very little|hardly at all|no(?:,? i (?:don't|do not))?|i (?:don't|do not) read much)", re.I)
_READING_RETURN = re.compile(
    r"what (?:are you reading(?: at the moment| just now)?|do you (?:usually|ordinarily) read)|"
    r"what do you like reading|what about you|is that what you meant|do you enjoy that", re.I,
)
_READING_VOICE = (
    ({"detective stories", "mysteries", "mystery novels"}, "I prefer a mystery that gives the reader the evidence before offering the explanation. One likes a fair chance of being wrong."),
    ({"ghost stories"}, "I like a ghost story best when there remains some doubt about the ghost."),
    ({"poetry", "poems"}, "A poet can be wonderfully exact where a scientist with half a page to spare is merely verbose."),
    ({"scripts", "plays", "stage directions"}, "There are things a good actor can do with a pause that no amount of ink in the margin will accomplish."),
    ({"exhibition catalogues", "exhibition catalogs", "catalogues", "catalogs"}, "An exhibition catalogue is most useful after one has looked. I dislike being told what I am about to admire."),
)

def compound_reading_reply(raw, previous):
    last = re.split(r"(?<=[.!?])\s+", previous.strip())[-1]
    if not _READING_PROMPT.search(last) or _QUOTED.search(raw) or inspect_identity(raw):
        return None
    parts = clauses(raw)
    groups = {m["kind"] for p in parts if not p.endswith("?") and
              (m := _READING_REPLY.fullmatch(normal(p)))}
    if len(groups) != 1:
        if not groups and len(parts) == 1 and _READING_NO.fullmatch(normal(raw)) and not raw.endswith("?"):
            return "No obligation. A book is poor company when one reads it to satisfy somebody else."
        return None
    questions = [normal(p) for p in parts if p.endswith("?")]
    if any(not _READING_RETURN.fullmatch(q) for q in questions):
        return None
    kind = next(iter(groups))
    line = next(line for names, line in _READING_VOICE if kind in names)
    if "is that what you meant" in questions:
        line = "Yes, precisely. " + line
    if any(q not in {"is that what you meant", "do you enjoy that"} for q in questions):
        line += " For my own pleasure, I keep returning to Hoffmann."
    return line

def taste_answer(request):
    if request["medium"].casefold() == "play":
        return ("theatre", "I don't know a play that answers to that description. I should hate to recommend one on the evidence of its title.")
    return ("books", "I can't think of a book to suit that description. I should rather disappoint you here than send you home with the wrong book.")

class ConversationAccessMixin:
    """One actual turn per input; replace only a proven unspoken repair."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.access_focus = None
        self.access_repairs = 0
        self.access_public_topics = []
        self._access_edge_receipt = None

    def turn(self, text):
        raw = text.strip()
        old = self.access_focus
        # Consume before entering a lower layer. Outer routes which emit a
        # different final turn also invalidate the receipt by exact history.
        delivered, self._access_edge_receipt = self._access_edge_receipt, None
        edge_status = {key: reachable(key, delivered, self.visitor, self.history)
                       for key in EDGES}
        previous_reply = self.history[-1][1] if self.history else ""
        previous_input = self.history[-1][0] if self.history else ""
        reply, trace = super().turn(text)
        # Preserve independent practical requests even when a higher
        # priority parent handled only another clause. Never modify guarded
        # or substantive private/evidence routes.
        route = trace.get("route")
        if turn_signal(raw) in {"release", "depart"} and not inspect_identity(raw):
            self.access_public_topics.clear()
        if route == "opinion500" and self.bank_topic in BANK:
            key = self.bank_topic
            self.access_public_topics = ([k for k in self.access_public_topics if k != key] + [key])[-8:]
        elif route in {"identity_boundary", "private_discretion", "opinion500_release"}:
            self.access_public_topics.clear()
        if (route in {"habit", "opinion_social", "opinion500", "ordinary_reaction"}
                and not trace.get("segment_basis") and trace.get("calls") == 0
                and self.history and self.history[-1] == (raw, reply)):
            omitted = trace.get("unhandled", [])
            recent = {s for _, s in self.history[-7:-1]}
            recovered = independent_moves(raw, omitted, recent)
            if recovered:
                spoken = reply
                # Remove only a known stock disclaimer, and only when all
                # previously unhandled questions are now covered.
                covered = set(trace.get("covered", [])) | {i for i, _, _ in recovered}
                parts = clauses(raw)
                remaining = [i for i in range(len(parts)) if i not in covered]
                if not any(parts[i].endswith("?") for i in remaining):
                    for suffix in (" As to the other question, I haven't an answer for you.",
                                   " I can't answer that question as it stands.",
                                   " I haven't an answer to the other question."):
                        if spoken.endswith(suffix):
                            spoken = spoken[:-len(suffix)]
                            break
                reply = spoken + " " + " ".join(s for _, _, s in recovered)
                self.history[-1] = (raw, reply)
                trace.update(covered=sorted(covered), unhandled=remaining,
                             composed_public_moves=[k for _, k, _ in recovered])
        # Releasing one subject is not a refusal to hear a new, explicit
        # question. Fulfil only a new request whose exact clause is uncovered.
        if (trace.get("route") == "habit" and trace.get("calls") == 0
                and trace.get("retrieved") == ["habit:release"] and trace.get("unhandled") == [1]
                and not _QUOTED.search(raw) and not inspect_identity(raw)):
            parts = clauses(raw)
            request = qualified_taste(parts[1]) if len(parts) == 2 else None
            tail = " As to the other question, I haven't an answer for you."
            if request and reply.endswith(tail) and self.history and self.history[-1] == (raw, reply):
                self.access_focus, answer = taste_answer(request)
                self.access_repairs = 0
                line = reply[:-len(tail)] + " " + answer
                self.history[-1] = (raw,line)
                trace.update(route="conversation_access", reason="release and explicit qualified taste request",
                             retrieved=["habit:release","access:qualified_taste"],
                             covered=[0,1], unhandled=[], superseded_route="habit")
                return line, trace
        if trace.get("route") != "repair" or trace.get("calls") != 0:
            self.access_repairs = 0
            self.access_focus = None
            # Do not infer focus from refusal, coercion or quoted speech.
            if not inspect_identity(raw) and not _QUOTED.search(raw):
                if any(s.startswith('private:comedy:') for s in trace.get('retrieved', [])):
                    self.access_focus = 'humour'
                    return reply, trace
                for topic, pattern in FOCUS:
                    if pattern.search(reply):
                        self.access_focus = topic
                        break
            return reply, trace
        self.access_focus = None
        if not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        recent = {spoken for _, spoken in self.history[-7:-1]}
        hit = choose(raw, old, recent)
        excluded = None
        if hit and hit[0] in EDGES and not edge_status[hit[0]]:
            excluded, hit = (hit[0] if answer_licensed(hit[0], raw, previous_reply) else None), None
        # A preference question can follow an explicit offer of tea even
        # if the response did not accept it or repeat the subject.
        if hit is None and re.fullmatch(r"do you take (?:milk|sugar)(?: in it)?", normal(raw)):
            offered = any(r[0] == "tea" and r[2].fullmatch(normal(previous_input)) for r in OPEN)
            if offered:
                # A question about habitual taste is answerable even if
                # the earlier offer was declined. No claim of drinking.
                ingredient = "sugar" if "sugar" in normal(raw) else "milk"
                hit = ("tea_preference", "tea", f"Very little {ingredient}, if any. I prefer to taste the tea.")
        # A clarification can follow an earlier unhandled company question,
        # but only its own fully specified wording is sufficient to reopen it.
        if hit is None and not _QUOTED.search(raw) and not inspect_identity(raw):
            hit = choose(raw, "company", recent) if COMPANY_CLARIFY[2].fullmatch(normal(raw)) and normal(raw).startswith("i ") else None
        if hit is None and not _QUOTED.search(raw) and not inspect_identity(raw):
            parts = clauses(raw)
            request = qualified_taste(parts[-1])
            if request and len(parts) > 1 and not taste_reply(raw, previous_reply) and all(_READING_REPLY.fullmatch(normal(p)) for p in parts[:-1]):
                topic, line = taste_answer(request)
                if line not in recent:
                    hit = ("qualified_taste", topic, line)
        if hit is None and not _QUOTED.search(raw) and not inspect_identity(raw):
            hit = social_intent(normal(raw), previous_reply, recent)
        if hit is None and not _QUOTED.search(raw) and not inspect_identity(raw):
            hit = social_continuation(normal(raw), previous_reply, recent)
        if hit is None and not _QUOTED.search(raw) and not inspect_identity(raw):
            hit = packet_reply(raw, previous_input, previous_reply, recent)
        if hit is None:
            if self.access_repairs >= 2:
                reading = compound_reading_reply(raw, previous_reply)
                if reading and reading not in recent:
                    hit = ("follow_own_reading_question", "books", reading)
        if hit is None:
            hit = reading_reply(raw, previous_reply) or taste_reply(raw, previous_reply)
        if hit is None:
            reading = compound_reading_reply(raw, previous_reply)
            if reading and reading not in recent:
                hit = ("follow_own_reading_question", "books", reading)
        if hit is None and not inspect_identity(raw) and not _QUOTED.search(raw):
            parts = clauses(raw)
            recovered = independent_moves(raw, range(len(parts)), recent)
            if recovered:
                covered = {i for i, _, _ in recovered}
                remaining = [i for i in range(len(parts)) if i not in covered]
                line = " ".join(s for _, _, s in recovered)
                if any(parts[i].endswith("?") for i in remaining):
                    line += " I haven't an answer to the other question."
                self.access_focus = None
                self.access_repairs = 0
                self.history[-1] = (raw, line)
                trace.update(route="conversation_access", reason="independent public moves",
                             retrieved=["access:composed:" + k for _, k, _ in recovered],
                             covered=sorted(covered), unhandled=remaining,
                             superseded_route="repair")
                return line, trace
        if hit is None and not inspect_identity(raw) and not _QUOTED.search(raw):
            hit = clarify_public_question(raw, previous_reply, old, recent) or recover(raw, previous_reply, old, recent)
            if hit:
                key, target, line = hit
                self.access_focus = target
                self.access_repairs = 0
                self.history[-1] = (raw, line)
                trace.update(route="conversation_access", reason="Commons-inspired bounded act or rejoinder",
                             retrieved=["commons:" + key], superseded_route="repair")
                if key == "quiet":
                    self.access_public_topics.clear()
                return line, trace
            resumed = resumed_topic(raw, self.access_public_topics, BANK, topic_key)
            if resumed:
                line = BANK[resumed].speech
                self.bank_topic = resumed
                self.bank_used.clear()
                self.access_repairs = 0
                self.history[-1] = (raw, line)
                trace.update(route="opinion500", reason="explicit return to previously spoken public opinion",
                             retrieved=[BANK[resumed].id + ":resumed"], superseded_route="repair")
                return line, trace
        if hit and answer_licensed(hit[0], raw, previous_reply):
            key, target, line = hit
            self.access_focus = None if key in {"grief_close", "visitor_departure", "silence_follow"} else target
            self.access_repairs = 0
            self.history[-1] = (raw, line)
            trace.update(route="conversation_access", reason="bounded ordinary-language access",
                         retrieved=["access:" + key], superseded_route="repair")
            self._access_edge_receipt = capture(key, self.visitor, self.history, raw, line,
                                                trace, _RULES_BY_KEY, normal)
            if key in EDGES and edge_status[key]:
                trace["reachability_edge"] = [delivered.key, key]
            return line, trace
        self.access_repairs += 1
        # Specific honest repair, still not a successfully answered question.
        # Only when an ordinary contextual hit was otherwise selected but
        # its exact predecessor was unlicensed. Other legitimate routes win.
        if excluded and not inspect_identity(raw) and not _QUOTED.search(raw):
            line = EDGES[excluded].clarification
            if line not in recent:
                self.history[-1] = (raw, line)
                trace.update(reason="contextual repertoire entry is not reachable",
                             repair_strategy="unreachable_referent",
                             blocked_contextual=excluded)
                return line, trace
        # An unresolved explicit question is not consent to change subjects.
        # Keep the repair honest and avoid assuming who initiated the visit.
        # This is a repair, not an answer or a successful conversational act.
        if (self.access_repairs >= 2 and any(p.endswith("?") for p in clauses(raw))
                and not inspect_identity(raw) and not _QUOTED.search(raw)):
            line = next((s for s in (
                "Forgive me. I have not answered your question.",
                "I am afraid I still misunderstand your question.",
            ) if s not in recent), None)
            if line:
                self.history[-1] = (raw, line)
                trace.update(reason="explicit question remains unresolved",
                             repair_strategy="question_acknowledgment")
                return line, trace
            return reply, trace
        # Break the interrogation loop without misclassifying a failed turn as
        # responsive. The new subject is explicit; the original input remains
        # unresolved and the trace still reports a repair.
        if self.access_repairs >= 2 and not inspect_identity(raw) and not _QUOTED.search(raw):
            line = next((s for s in (
                "I haven't quite followed you. Tell me, do you read much?",
                "I think we are talking at cross purposes. What brought you here today?",
                "Forgive me, I have lost the thread. Perhaps we should speak of something else.",
            ) if s not in recent), None)
            if line:
                self.history[-1] = (raw, line)
                trace.update(reason="unresolved input; explicit conversation repair", repair_strategy="subject_invitation")
                return line, trace
        return reply, trace
