"""Small Commons-inspired access primitives for the existing offline Doctor.

Original rules and wording; no imported AIML dialogue, no learned beliefs.
Full-match patterns, explicit referents and actual preceding speech are
required. Unknown or ambiguous language remains unresolved.
"""
import re

def surface(raw):
    body = raw.casefold().replace("’", "'").strip()
    body = re.sub(r"\s+", " ", body)
    return body.rstrip(".?!").strip()

# Alternate interrogative envelopes, not free keyword or substring matching.
_OPINION = re.compile(
    r"(?:what (?:are your thoughts on|is your feeling about|is your attitude towards?)|"
    r"how (?:do you regard|would you describe your view of)|"
    r"do you have (?:an opinion|any thoughts) (?:on|about)|"
    r"would you care to give your opinion (?:on|of)) (?P<subject>[^?!.;]{1,100})"
)
def opinion_surface(raw, bank, key):
    if not raw.strip().endswith("?"):
        return None
    m = _OPINION.fullmatch(surface(raw))
    if not m:
        return None
    subject = key(m["subject"])
    return subject if subject in bank else None

# Each card responds to a concrete communicative act; wildcard slots are
# constrained by grammatical and lexical context, not reflected verbatim.
_OPEN = (
    ("greet", "company", r"(?:hi|hello|hey|good (?:morning|afternoon|evening))(?:,? doctor)?[, ]+(?:how are (?:things|you(?: doing)?)|how (?:have you been|goes it))",
     ("Quite tolerably, thank you. Have you come far?", "Well enough. Do come in.")),
    ("courtesy", "company", r"i hope (?:this|it) (?:isn't|is not) an? (?:inconvenient|awkward|bad) (?:moment|time)",
     ("Not particularly. Sit down, if you like.", "You have caught me at a reasonably convenient moment.")),
    ("arrival", "journey", r"i (?:was passing|passed) (?:the house|your house|your door) (?:on my way (?:to|from) (?:the village|town)|and thought i (?:would|might) call)",
     ("A fortunate coincidence. How are things in the village?", "Then I need not accuse you of making a special expedition.")),
    ("reading", "books", r"i (?:have|have been|'ve|'ve been) reading (?:rather a lot|a great deal|quite a lot|much more) lately",
     ("What sort of books have you been reading?", "Anything worth recommending?")),
    ("book_preference", "books", r"i (?:rather |quite |particularly |really )?(?:like|enjoy|prefer|love) (?:reading )?(?:(?:historical |detective |gothic |old )?(?:novels|fiction|travel journals|travel books|biographies|mysteries|detective stories))(?: and (?:old |historical |detective )?(?:novels|fiction|travel journals|travel books|biographies|mysteries|detective stories))?",
     ("A good book is better company than a great many people. What appeals to you about those?",)),
    ("biography", "books", r"(?:do you find|do you consider|are) biographies interesting(?: to you)?",
     ("Sometimes. The author who sets out to defend his subject is often the most revealing of all.",)),
    ("author", "books", r"(?:do you have|have you) a favou?rite author",
     ("Hoffmann, among others. He understood that a little absurdity need not spoil a serious tale.",)),
    ("experiment", "science", r"i (?:have been|'ve been|am) (?:working on|conducting|trying) an experiment(?: of my own)?",
     ("Indeed? What have you been trying to establish?", "Then tell me what you hoped the experiment would show.")),
    ("repeat", "science", r"i (?:cannot|can't|couldn't|could not|have been unable to) (?:reproduce|replicate|repeat) (?:the|my) (?:observation|result|results|experiment)",
     ("Then the first result is still an observation, not a conclusion. What changed between the attempts?",)),
    ("credit", "company", r"my (?:coworker|co-worker|colleague|assistant) (?:keeps taking|takes|is taking|took) credit for my work",
     ("An agreeable arrangement for your colleague. Have you kept any record of whose work it was?",)),
    ("closing", None, r"(?:anyway[, ]+|well[, ]+)?i should (?:probably |perhaps )?(?:get going|be going|take my leave|leave now)",
     ("Very well. Good evening to you.", "Then I shall not detain you.")),
    ("quiet", None, r"(?:please )?(?:stop asking(?: me questions)?|no more questions|drop (?:it|the subject)|leave (?:it|the subject) alone)",
     ("Very well. We needn't pursue it.",)),
)

# Immediate context only: explicit lexical anchors in what was actually said
# and a full visitor clause. Do not treat a bare yes as an answer to what/why.
_FOLLOW = (
    ("variable", "science", r"(?:experiment|observation|attempts|result|establish|show)\b",
     r"(?:the |my )?results? (?:is|are|was|were|seem) (?:rather |quite |very )?(?:inconsistent|unreliable|different|variable)",
     ("Then find out which condition differs between trials before you abandon the experiment.",)),
    ("apparatus", "science", r"\b(?:experiment|observation|attempts|result|condition|trials|failure)\b",
     r"(?:perhaps |i suspect |i think )?my (?:apparatus|instrument|equipment) (?:is|may be|might be) (?:at fault|to blame|faulty)",
     ("Test the apparatus independently. It is surprisingly easy to spend an afternoon investigating one's instruments instead of one's subject.",)),
    ("confront", "company", r"\b(?:colleague|whose work|record)\b",
     r"i(?: am|'m) not sure (?:whether|if) (?:i should |to )confront (?:him|her|them)",
     ("I should first make certain of my evidence. An accusation without it is a gift to the accused.",)),
    ("book_taste", "books", r"\b(?:books have you been reading|anything worth recommending)\b",
     r"(?:mostly |chiefly |rather a lot of )?(?:detective stories|mysteries|fiction|biographies|history|novels)",
     ("A good book is better company than a great many people. What appeals to you about those?",)),
)
def recover(raw, previous_reply, old_focus, recent):
    body = surface(raw)
    if not body or len(body) > 180:
        return None
    hits = [(key, topic, lines) for key, topic, pattern, lines in _OPEN
            if re.fullmatch(pattern, body)]
    if not hits:
        hits = [(key, topic, lines) for key, topic, cue, pattern, lines in _FOLLOW
                if old_focus == topic and re.search(cue, previous_reply, re.I)
                and re.fullmatch(pattern, body)]
    if not hits and old_focus == "books" and previous_reply in {line for key, _, _, lines in _OPEN if key == "book_preference" for line in lines}:
        if not raw.rstrip().endswith("?") and re.fullmatch(
            r"(?:i (?:like|enjoy) (?:seeing how )?the characters(?: change)?|(?:mostly |chiefly )?the (?:characters|people in them))", body
        ):
            hits = [("literary_character", "books", (
                "A character is most interesting when his conduct surprises us without ceasing to be credible.",
                "The author who sets out to defend his subject is often the most revealing of all.",
            ))]
    # A challenge to the delivered literary judgment, not a general
    # keyword match on character or change. No private or reported speech.
    if not hits and old_focus == "books" and previous_reply == (
        "A character is most interesting when his conduct surprises us without ceasing to be credible."
    ):
        if raw.rstrip().endswith("?") and re.fullmatch(
            r"(?:must|does|do) (?:a character|characters|the protagonist|the hero) (?:have to )?(?:change|develop|evolve) (?:to be|to remain) (?:interesting|compelling|worth reading about)", body
        ):
            hits = [("literary_change", "books", (
                "Not necessarily. A man may remain quite himself while the circumstances in which we see him alter considerably.",
            ))]
    # Concede the possibility without abandoning the preceding claim.
    if not hits and old_focus == "books" and previous_reply == (
        "Not necessarily. A man may remain quite himself while the circumstances in which we see him alter considerably."
    ):
        if raw.rstrip().endswith("?") and re.fullmatch(
            r"(?:but )?(?:surely )?(?:can |could )?(?:circumstances|events|experience) (?:can |could )?(?:change|alter) (?:a man's|a person's|his|one's) (?:convictions|beliefs|principles)", body
        ):
            hits = [("literary_concession", "books", (
                "Certainly. I did not say that a man cannot change, only that a novelist need not insist upon it.",
            ))]
    if len(hits) != 1:
        return None
    key, topic, lines = hits[0]
    line = next((line for line in lines if line not in recent), None)
    return (key, topic, line) if line else None

_RETURN = re.compile(r"(?:let us |let's |can we |may we )?(?:return to|go back to|back to) (?P<subject>[^?!.;]{1,100})")
def resumed_topic(raw, parked, bank, key):
    m = _RETURN.fullmatch(surface(raw))
    if not m:
        return None
    subject = key(m["subject"])
    return subject if subject in parked and subject in bank else None


# Question types describe the last actual spoken question. A question is not
# licensed by a topic label, and a bare acknowledgement is not a WH answer.
from dataclasses import dataclass

@dataclass(frozen=True)
class SpokenQuestion:
    text: str
    kind: str

def spoken_question(speech):
    pieces = re.findall(r"[^.!?]+\?", speech or "")
    if not pieces:
        return None
    question = pieces[-1].strip()
    body = surface(question)
    body = re.sub(r"^(?:well|now|tell me|pray|then)[, ]+", "", body)
    if re.match(r"^(?:what|who|whom|whose|which|where|when|why|how)\b", body):
        kind = "open"
    elif re.match(r"^(?:do|does|did|is|are|am|was|were|have|has|had|can|could|would|will|shall|should|must|may)\b", body):
        kind = "alternative" if re.search(r"\bor\b", body) else "polar"
    else:
        kind = "unknown"
    return SpokenQuestion(question, kind)

_BARE_ACK = re.compile(r"(?:yes|no|yeah|nope|quite|indeed|right|sure|of course|i see|mm+|hmm+)")
_CLARIFY = re.compile(r"(?:pardon(?: me)?|come again|what do you mean|i (?:don't|do not) understand|i (?:didn't|did not) catch that|(?:could|can|would) you repeat (?:that|the question))")
_RELEASE = re.compile(r"(?:please )?(?:stop (?:asking(?: me questions)?|talking|speaking)|no more questions|be quiet|drop (?:it|the subject)|leave (?:it|the subject) alone)")
_DEPART = re.compile(r"(?:(?:well|anyway)[, ]+)?(?:i (?:must|have to|need to|ought to|should) (?:probably |perhaps )?(?:go|get going|be going|head home|take my leave|leave now)|goodbye|good night|farewell)")

def turn_signal(raw):
    body = surface(raw)
    if _CLARIFY.fullmatch(body):
        return "clarify"
    if _RELEASE.fullmatch(body):
        return "release"
    if _DEPART.fullmatch(body):
        return "depart"
    if not raw.rstrip().endswith("?") and _BARE_ACK.fullmatch(body):
        return "ack"
    return None

def question_relation(raw, question):
    if question is None:
        return "none"
    signal = turn_signal(raw)
    if signal in {"release", "depart", "clarify"}:
        return signal
    if signal == "ack":
        return "candidate_polar" if question.kind == "polar" else "insufficient"
    if raw.rstrip().endswith("?"):
        return "new_question"
    return "unclassified"

def clarify_public_question(raw, previous_reply, old_focus, recent):
    # Only repeat the question from a recognized public conversational
    # family. Do not echo arbitrary private speech or visitor-provided text.
    if turn_signal(raw) != "clarify" or old_focus not in {"books", "science", "company", "journey"}:
        return None
    question = spoken_question(previous_reply)
    if not question:
        return None
    allowed = {line for _, topic, _, lines in _OPEN if topic == old_focus for line in lines}
    allowed.update(line for _, topic, _, _, lines in _FOLLOW if topic == old_focus for line in lines)
    if previous_reply not in allowed:
        return None
    line = "I asked you this: " + question.text
    if line in recent:
        return None
    return ("clarify_question", old_focus, line)
