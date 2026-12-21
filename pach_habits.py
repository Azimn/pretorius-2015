"""An opt-in, offline social repertoire. State follows what was actually said."""
from dataclasses import dataclass
import re
from time import perf_counter

from pach_character import select_opinion
from pach_ordinary import OrdinaryVisit, _CONTINUE, _FATIGUE, _INVITE, _OBLIGED, _QUOTE
from pach_listening import social_move

HABITS = "hybrid-integrated-habits-offline"
_SPLIT = re.compile(r"(?<=[.!?])\s+|;\s*|,\s+(?=(?:but|yet|and|though)\s+(?:i|could|may|might|would|will|do|did|can|shall|should|is|are|let)\b)", re.I)
_JOIN = re.compile(r"^(?:but|yet|and|though)\s+", re.I)
_GUARD = re.compile(r"\b(?:if|unless|supposing|perhaps|as though|wish i (?:were|had))\b", re.I)
# Don't treat a stranger's account, quotation or conjecture as an action that happened.
_RISK = re.compile(r"\b(?:not|never|neither|nor|cannot|can't|couldn't|wouldn't|didn't|don't|won't)\b", re.I)
_CLOSER = re.compile(
    r"(?:good ?night|goodbye|farewell|i (?:must|had better|should|ought to) (?:be going|go|leave|be on my way)"
    r"|i (?:fear|think) i (?:must|ought to|had better|should) (?:be going|go|leave|be on my way)"
    r"|that will do for (?:now|tonight))(?:,? (?:sir|doctor))?", re.I)
_GREETING = re.compile(r"(?:good (?:morning|afternoon|evening)(?: to you)?|hello)(?:,? (?:sir|doctor|doctor pretorius))?", re.I)
# "Good evening" can bid someone farewell, but only a visit underway and
# an explicit present departure cue license reading it that way here.
_ENTRY = re.compile(r"(?:may|might|could|can) i (?:come in|enter)(?:,? (?:sir|doctor|doctor pretorius|please))?\?", re.I)
_EVENING = re.compile(r"good evening(?:,? (?:sir|doctor|doctor pretorius))?", re.I)
_EXIT_CUE = re.compile(
    r"i (?:must|should|ought to|had better|have to) "
    r"(?:(?:go|leave|be going|be off|be on my way|(?:be|get|head) (?:back|home))"
    r"(?: (?:now|(?:before|while|or else) [a-z][a-z ,'’\-]{0,95}))?"
    r"|lock up before [a-z][a-z ,'’\-]{0,95})"
    r"|i(?:'ll| will| shall| won't| shall not| will not) "
    r"[a-z][a-z ,'’\-]{0,70} on (?:my|the) way home", re.I,
)

_BARE_OK = re.compile(r"(?:yes|certainly|quite|of course|i see|very well|that will do|as you say)", re.I)
_OFFICE = r"(?:(?:my|our) (?:aunt|uncle|father|mother|sister|brother|cousin|daughter|son|niece|nephew|friend|neighbour|neighbor|colleague))"
_ASK = r"(?:(?:might|could|may|can) i|should you mind if i)"
_ROOM_OBJECTS = r"(?:valise|bag|parcel|basket|case|coat|umbrella)"
_ROOM_PLACES = r"(?:wall|table|chair|door|peg|bench)"
_THANKS = re.compile(r"(?:(?:i )?thank you|many thanks|much obliged|i (?:am|'m) (?:much )?obliged(?: to you)?)(?: for (?:hearing me out|listening|receiving me))?(?:,? (?:sir|doctor))?", re.I)
_STOP = re.compile(
    r"(?:i (?:would|should) rather (?:not (?:say(?: what happened)?|tell you(?: about it)?|explain(?: it)?|discuss it|speak of it|talk of it)|keep it to myself)"
    r"|(?:can|could|may|might|shall) we (?:change the subject|(?:speak|talk) (?:of|about) something else)"
    r"|let (?:us|'s) (?:talk|speak) (?:of|about) something else|i (?:will not|won't) discuss (?:it|that|the subject))", re.I)
_SLEEP = re.compile(r"i (?:am|'m|feel) (?:quite |very |rather |a little )?(?:tired|weary|worn out|exhausted)(?: (?:today|tonight|this evening|after [a-z ]{1,50}))?", re.I)
_INTEREST = r"(?P<kind>binding books|sketching|drawing|painting|gardening|collecting coins|pressing flowers|bookbinding|woodcarving|playing the violin)"
_COURTESY = {
    "privacy": ("Of course. You owe me no explanation.", "Very well. That is your affair."),
    "release": ("Very well. We needn't speak of it.", "By all means. Let us leave it there."),
    "thanks": ("You're quite welcome.", "Not at all."),
    "parting": ("Good night. Mind the step.", "I won't keep you. Good night."),
    "rest": ("Sit a moment. You needn't be entertaining.", "Take a chair. We've no need to hurry."),
}

@dataclass(frozen=True)
class Move:
    key: str
    lines: tuple[str, ...]
    topic: str | None = None
    score: int = 40
    d: object = None

def m(key, *lines, topic=None, score=40, d=None):
    return Move(key, lines, topic, score, d)

# Recognizers use full clause boundaries. They are not substring fallbacks.
# Leads: Alpha holder/interrupt, ALICE2 THAT, Anna professions, DOCTOR priority;
# see research/rule_donors/atlas/README.md. All public speech is original.
_DIRECT = (
    (r"(?:good heavens,? )?" + _ASK + r" (?:sit(?: down)?|take (?:the|this|that|a) (?:chair|seat))(?: (?:beside you|by the (?:fire|stove|door|window)|here|there))?(?:,? (?:if i may|please|doctor|sir))?",
     m("seat","Certainly. Sit down.","Do. There's no ceremony about a chair.",topic="seat",score=90)),
    (r"(?:(?:may|might|could|can) i (?:sit(?: down)? (?:for a moment|a minute|for a minute|a moment)|have a chair)|(?:would|do) you mind if i (?:sat|sit)(?: down)?(?: (?:for a moment|a minute|for a minute|a moment))?|i(?:\'ll| will| shall) sit(?: down)?,? if i may)(?:,? (?:doctor|sir))?",
     m("seat","Certainly. Sit down.","Do. There's no ceremony about a chair.",topic="seat",score=90)),
    (r"(?:(?:i had better|i should like to) sit(?: down)?,? if i may|do you mind if i sit(?: down)?)",
     m("seat","Certainly. Sit down.","Do. There's no ceremony about a chair.",topic="seat",score=90)),
    (_ASK + r" (?:warm myself|sit a little|stand) (?:by|near) (?:the )?(?:fire|stove|hearth)",
     m("warm","Do come nearer the fire.","Certainly. Warm yourself first.",topic="warm",score=90)),
    (_ASK + r" (?P<op>open|close|shut) (?:the|this|that) (?:window|door)(?: (?:a (?:little|fraction|crack)|for a moment))?(?:,? please)?", None),
    (_ASK + r" (?:set|put|leave|keep) (?:down )?(?:this|my|the|a) " + _ROOM_OBJECTS
       + r"(?: down)?(?: (?:by|near|against|under|on|beside) (?:the|your|that) " + _ROOM_PLACES
       + r")?(?: for (?:a moment|a minute|a little while))?(?:,? too)?",
     m("set_down","By all means. It needn't stay in your hands.","Certainly. Put it down.",score=90)),
    (r"(?:would|do) you mind if i (?:sit|sat)(?: a little)? (?:near|nearer|by|beside) (?:the )?(?:fire|stove|hearth)",
     m("warm","Do come nearer the fire.","Certainly. Warm yourself first.",topic="warm",score=90)),
    (r"(?:have you|do you have|could you spare|might i have) (?:a|one) (?:moment|minute)(?: to spare)?",
     m("time","A moment, certainly. What is it?","Come to the point. I have a moment.",topic="offer_time",score=90)),
    (r"(?:(?:do|would) you mind if i stay|(?:might|may|could) i stay)(?: (?:a (?:while|little longer)|for a moment))?",
     m("stay","Stay a little, by all means.","You needn't go on my account.",topic="offer_time",score=90)),
    (r"(?:would you (?:care for|like)|(?:may|might) i (?:pour|offer) you) (?:some|a little|a (?:glass|cup) of) (?P<drink>gin|tea|sherry|water|wine)", None),
    (r"(?:would there be|(?:could|may|might) i have|i should (?:like|be grateful for)) (?:some|a little|a (?:glass|cup) of) (?P<need>water|tea|gin)", None),
    (r"(?:have you seen|do you know where is|where (?:is|have you put)) (?:my|the|a) (?P<thing>coat|umbrella|valise|parcel|gloves|bag|hat)", None),
    (r"(?:why (?:do|would) you mistrust|(?:why|what makes you) doubt) (?:an? )?(?:single observation|observation (?:made|taken) only once)",
     m("one_observation","Because a mistake can happen once as easily as a discovery. Do it again.",score=94)),
)
_DIRECT = tuple((re.compile(p,re.I),move) for p,move in _DIRECT)
_DISCLOSE = tuple((re.compile(p,re.I), move) for p,move in (
    (r"(?:i (?:received|have had|had|got|have just received) (?:a|another) letter(?: from " + _OFFICE + r")?(?: (?:today|this morning|yesterday|this afternoon))?|"
     + _OFFICE + r" (?:has )?(?:sent|written)(?: me)? (?:a letter|to me)(?: (?:today|yesterday))?)",
     m("letter","Was it news you had been expecting?","Welcome news, I hope?",topic="letter")),
    (_OFFICE + r" (?:has|had|is) (?:been )?(?:ill|unwell|sick)(?: (?:lately|recently|this week))?",
     m("family_news","I'm sorry to hear it. How are they getting on?","I hope there's some improvement.",topic="family")),
    (r"(?:i (?:am|'m) (?:a little |rather |quite )?(?:worried|frightened|upset|anxious)(?: (?:this evening|today|tonight))?|i (?:am|'m) in (?:a little|some) trouble)",
     m("concern","You needn't tell me more than you wish. What is troubling you?","Sit a moment first. Then tell me what you can.",topic="issue")),
    (r"(?:i (?:am|work as) (?:a|an) (?:printer|typesetter|bookbinder|engraver|optician|physician|surgeon|chemist|clockmaker|seamstress|librarian)|i keep the books (?:for|at) (?:a|the) (?:shop|printing house|bookshop|surgery))",
     m("occupation","What part of the work do you like best?","Do you still find the work interesting?",topic="trade")),
    (r"i (?:have taken (?:up|to)|took up|spend my evenings) " + _INTEREST + r"(?: since (?:the )?(?:autumn|spring|winter|summer|christmas))?",
     m("hobby","What drew you to it in the first place?","What is it about the work that keeps your interest?",topic="hobby")),
    (r"i (?:have )?walked (?:all the way )?from (?:the station|town|the village|the college|home)(?: (?:today|this afternoon|in the rain))?",
     m("journey","Then don't be in a hurry to stand. Take a chair.","You may as well sit down after that.",topic="seat")),
    (r"(?:i (?:have )?brought (?:a|the|this) letter|i have a letter (?:for you|with me))",
     m("letter_carried","Is it meant for me?","Does it concern me?",topic="letter")),
    (r"(?:i (?:am|come) only to (?:pay my respects|say good evening)|forgive (?:the intrusion|my intrusion)|i only meant to pay my respects)",
     m("courtesy","No offence at all. It is a civil thing to call.","There's nothing to forgive.")),
))
_REJOINDERS = (
    ("seat", r"(?:no,? thank you|(?:i (?:shall|will|would rather) stand)(?: a little longer)?)", m("seat_decline","As you please. The chair won't take offence.","Very well. Stand, then.",score=75)),
    ("seat", r"(?:yes,? thank you|a seat (?:would|will) (?:help|be welcome)|(?:i (?:shall|will) (?:sit|take it)))", m("seat_accept","By all means. Make yourself comfortable.","Quite. Take your time.",score=75)),
    ("warm", r"(?:yes,? thank you|that is (?:much|rather) better|(?:it|that) (?:would|will) do me good)", m("warm_accept","Good. Better than standing in the draught.","Very well. Stay there a minute.",score=75)),
    ("window", r"(?:no,? leave it shut(?:,? please)?|on second thought,? leave it (?:shut|closed)|i (?:should|would) rather leave it shut)", m("window_cancel","Then leave it shut.","Quite. No need to open it.",score=78)),
    ("letter", r"(?:he|she|they) (?:means?|intends?|plans?) to (?:come|visit)(?: on (?:sunday|monday|tuesday|wednesday|thursday|friday|saturday))?(?: instead)?", m("letter_visit","Will you be glad of the visit?","Does that suit you?",score=74)),
    ("family", r"(?:he|she|they) (?:is|are) (?:getting better|recovering|a little better|much better)", m("family_better","I'm glad to hear it.","That is good news.",score=74)),
    ("hobby", r"(?:i (?:like|enjoy) (?:the quiet|the patience it takes|working with my hands)|it (?:quiets|settles) my mind)", m("hobby_reason","There is much to be said for work which quiets the mind.","A little peace is no small thing.",score=72)),
)
_REJOINDERS = tuple((topic,re.compile(p,re.I),move) for topic,p,move in _REJOINDERS)
_MATERIAL = re.compile(r"(?:no|rather|actually),? it was (?P<new>copper|brass|pewter|silver|glass|wood|iron|tin)(?: all along)?",re.I)
_MATERIAL_LEAD = re.compile(r"i (?:thought|said) it was (?P<old>copper|brass|pewter|silver|glass|wood|iron|tin)",re.I)
_INVITE_REFUSAL = re.compile(r"i (?:do not|don't|would rather not) (?:wish to go|want to go|go|accept)",re.I)
_TRUST = re.compile(r"(?:you (?:are|were) right|i (?:agree|thought so)) about (?:the )?(?P<claim>draught|cold|chair|fire|window)",re.I)

def clauses(text):
    text = text.replace("’", "'")
    if _QUOTE.search(text):
        # Mask punctuation inside a quoted utterance without editing its original text.
        # Any clause containing the quote will still abstain from matching.
        chars = list(text)
        close = None
        for i,c in enumerate(text):
            if close:
                if c == close and not (c == "'" and i and i+1 < len(text) and text[i-1].isalpha() and text[i+1].isalpha()):
                    close = None
                    if i and text[i-1] in ".!?":
                        chars[i] = "."
                elif c in ".!?;,":
                    chars[i] = " "
            elif c in {'"', "“", "‘"}:
                close = {'"':'"', "“":"”", "‘":"'"}[c]
            elif c == "'" and (i == 0 or not text[i-1].isalnum()):
                close = "'"
        position = 0
        parts = []
        for match in _SPLIT.finditer("".join(chars)):
            parts.append(text[position:match.start()].strip())
            position = match.end()
        return [x for x in parts+[text[position:].strip()] if x]
    return [part.strip() for part in _SPLIT.split(text) if part.strip()]

# An incidental reason and an explicit request can be one sentence. Do
# not teach global clause splitting about "so"; only room permissions may
# claim this tail, and the preceding reason remains unhandled.
_ROOM_CONNECTOR = re.compile(r", +so +(?=(?:(?:could|might|may|can) i|would you mind if i)\b)", re.I)
_ROOM_GUARD = re.compile(r"\b(?:if|unless|suppose|supposing|imagine|wonder whether|asked whether)\b", re.I)
_NAMED_ROOM_OBJECT = re.compile(rf"(?:only |just )?(?:the|my|this) (?P<object>{_ROOM_OBJECTS})(?:,? if you please)?", re.I)
_POINTED_ROOM_ASK = re.compile(
    rf"(?P<prefix>{_ASK} (?:set|put|leave) (?:down )?)it"
    rf"(?P<tail>(?: down)? (?:by|near|against|under|on|beside) (?:the|your|that) {_ROOM_PLACES}"
    r"(?: for (?:a moment|a minute|a little while))?(?:,? too)?[?])", re.I,
)


def room_segments(pieces, raw):
    if _QUOTE.search(raw):
        return pieces, False
    out = []
    changed = False
    for part in pieces:
        match = _ROOM_CONNECTOR.search(part)
        head = part[:match.start()] if match else part
        if match and not _ROOM_GUARD.search(head) and part.endswith("?"):
            tail = part[match.end():]
            move = recognize(tail, None)
            if move and move.key in {"seat", "warm", "set_down", "air_open", "air_shut"}:
                out.extend((head, tail))
                changed = True
                continue
        out.append(part)
    return out, changed


def recognize(text, last):
    if _QUOTE.search(text):
        return None
    body = _JOIN.sub("",text).rstrip(" ,.?!")
    body = re.sub(r"^(?:(?:well|i say|forgive me), +|by way of thanks,? +)","",body,flags=re.I)
    body = re.sub(r",? (?:if you please|please|now)$","",body,flags=re.I)
    body = re.sub(r"^(?:may|could|might) i ask (?=why |what |whether )","",body,flags=re.I)
    if not body:
        return None
    stopped = social_move(text)
    silent = re.fullmatch(r"(?:please |kindly )?(?:do not|don't) ask (?:why|how|about) \S.{1,95}",body,re.I)
    if _STOP.fullmatch(body) or silent or stopped in {"release","privacy","loss_privacy"}:
        privacy = silent or stopped in {"privacy","loss_privacy"} or body.casefold().startswith("i ")
        key = "privacy" if privacy else "release"
        return m(key,*_COURTESY[key],score=95)
    if _ENTRY.fullmatch(text.strip()):
        return m("entry", "Do come in.", score=84)
    if _GREETING.fullmatch(body):
        greeting = body.lower().split(",")[0]
        if greeting not in ("good morning","good afternoon","good evening"):
            greeting = "Good evening"
        return m("welcome",greeting.capitalize()+". Do come in.",score=20)
    if re.fullmatch(r"(?:i (?:must|should|ought to|had better|have to) (?:lock up|be back)(?: before [a-z' ]{1,80})|i(?:'ll| will| shall| won't| will not) [a-z' ]{1,60} on (?:my|the) way home|i(?:'ve| have) kept you (?:late|long enough)|i(?:'ll| will| shall) say good evening|thank you and good evening)", body, re.I):
        return m("parting",*_COURTESY["parting"],score=82)
    if _CLOSER.fullmatch(body) or re.fullmatch(r"i (?:must|should|ought to|had better|need to) (?:go|leave|be going|be off|get home|head home)(?: (?:before|while) (?:i|it|the|my|we|they) [a-z' ]{1,70}| now| soon)?", body, re.I):
        return m("parting",*_COURTESY["parting"],score=82)
    if _THANKS.fullmatch(body):
        return m("thanks",*_COURTESY["thanks"],score=35)
    for topic, pattern, move in _REJOINDERS:
        if last==topic and pattern.fullmatch(body):
            return move
    for old_topic in (("fatigue",) if last=="seat" else ("invitation",) if last=="invitation" else ()):
        for rule in _CONTINUE[old_topic]:
            if rule.accepts.fullmatch(text):
                return m("rejoinder_"+rule.key,rule.speech,score=75)
    # Permission tails do not state a hypothetical condition.
    permission = re.fullmatch(r"(?:(?:i had better|i should like to) sit(?: down)?,? if i may|"
                              r"(?:do|would) you mind if i (?:(?:sat|sit)(?: down)?(?: (?:for a moment|a minute|for a minute|a moment))?|stay(?: (?:a (?:while|little longer)|for a moment))?)(?:,? (?:doctor|sir))?)",
                              body,re.I)
    indirect_warm = re.fullmatch(r"(?:would|do) you mind if i (?:sit|sat)(?: a little)? (?:near|nearer|by|beside) (?:the )?(?:fire|stove|hearth)", body, re.I)
    if _GUARD.search(body) and not (permission or indirect_warm):
        return None
    if stopped == "loss":
        return m("loss","I'm sorry. There is no need to say any more than you wish.","I'm very sorry to hear it.",score=92)
    for pattern, move in _DIRECT:
        hit = pattern.fullmatch(body)
        if hit:
            if move:
                return move
            arg = hit.groupdict()
            if "op" in arg:
                op = arg["op"].lower()
                return m("air_"+op,"Certainly. "+("Open it a little." if op=="open" else "Shut it by all means."),
                         topic="window",score=90)
            if "drink" in arg:
                drink = arg["drink"].lower()
                return m("visitor_offer", "A little gin would be agreeable, thank you." if drink=="gin" else "No, thank you. Not at present.", score=90)
            if "need" in arg:
                return m("visitor_request_drink","I can't promise what's at hand. Let us see about "+arg["need"].lower()+".",score=88)
            if "thing" in arg:
                return m("missing_object","I can't tell you where the "+arg["thing"].lower()+" is. Where did you last have it?",score=87)
    if re.fullmatch(r"(?:do you (?:like|enjoy|care for)|are you (?:fond of|partial to)) the theat(?:re|er)",body,re.I):
        return m("taste_stage","Yes. I prefer a play that leaves a little work for the audience.",
                 "Indeed. Though a man shouldn't make a habit of applauding before the curtain falls.",score=92)
    if re.fullmatch(r"(?:do you (?:think|suppose)|would you say) (?:that )?kindness (?:for (?:display|show)|done for (?:display|show)) is (?:really )?kindness(?: at all)?",body,re.I):
        return m("show_kindness","It may be of real use to the person who receives it. That doesn't make the giver any less vain.",score=94)
    opinion = select_opinion(text)
    if opinion:
        return m("existing_opinion",*opinion.lines,score=92,d=opinion)

    # Public social moves, after existing opinion and privacy recognition.
    # Full clause matches preserve ownership; no biographical claims.
    for pattern, move in (
        (r"(?:what (?:sort|kind) of work do you do|what do you do for a living|are you a scientist|what is your research about|what (?:are you|have you been) working on(?: today| this afternoon)?)", m("public_work","My occupation? I investigate the rather inconvenient distinction between living things and dead ones.","Research is my occupation, though it has not always been a lucrative one.",score=90)),
        (r"(?:do you (?:get|have) much company(?: up here)?|do you have many visitors|do people visit you often)", m("public_company","I enjoy company when it is good. I am not obliged to accept the inferior variety.","I enjoy my own company. There are occasions on which I enjoy somebody else's.",topic="public_company",score=90)),
        (r"(?:do you read much|are you much of a reader|do you enjoy reading)", m("public_reading","A scientific education need not exclude literature.","There is considerable pleasure in a well-constructed argument, even in fiction.",topic="public_reading",score=90)),
        (r"(?:i work (?:at|in) a bookshop(?: in town)?|i sell books for a living|i am a bookseller(?: by profession)?)", m("public_bookseller","A useful occupation. Do your customers actually read what they buy?","Then you have an opportunity to observe the peculiar tastes of the public.",topic="public_bookseller",score=65)),
        (r"(?:i only wanted to get acquainted|i simply wanted to get acquainted|i have come merely to make your acquaintance)", m("public_acquaintance","Then we need not conduct an examination.","Very well. We may dispense with the formalities of a consultation.",score=65)),
        (r"(?:what (?:sort|kind) of (?:novels?|fiction) do you enjoy|which sorts of novels interest you)", m("public_novels","I prefer an interesting premise to an elaborate description of the furniture.","A novel ought to permit its characters some intelligence.",topic="public_novels",score=90)),
        (r"(?:i saw a good play recently|i went to the theatre last week|i finally managed to see a play)", m("public_play","And what did you see?","Was the performance as good as the play itself?",topic="public_play",score=65)),
    ):
        if re.fullmatch(pattern, body, re.I):
            return move
    for topic, pattern, move in (
        ("public_bookseller",r"mostly novels",m("bookseller_novels","Fiction is evidently more marketable than instruction.",score=75)),
        ("public_play",r"it was a comedy",m("play_comedy","A difficult form. Bad tragedy is frequently comic without intending to be.",score=75)),
        ("public_reading",r"what sort of books",m("reading_taste","Books in which the author has something to say.",score=75)),
        ("public_company",r"does that suit you",m("company_suits","On the whole, yes.",score=75)),
    ):
        if last == topic and re.fullmatch(pattern, body, re.I):
            return move
    if text.rstrip().endswith("?") or _RISK.search(body):
        return None
    for pattern,move in _DISCLOSE:
        if pattern.fullmatch(body):
            return move
    if _SLEEP.fullmatch(body) or _FATIGUE.fullmatch(body):
        return m("weary",*_COURTESY["rest"],topic="seat")
    if _INVITE.fullmatch(body):
        return None  # Does not license a judgment without an expressed problem.
    if _TRUST.fullmatch(body) and last in {"seat","warm","window"}:
        return m("qualified_agreement","Quite. One needn't make much of it.",score=50)
    # A backchannel preserves space, but cannot take the place of a requested answer.
    if last and _BARE_OK.fullmatch(body):
        return m("backchannel","Very well.",score=20)
    return None

class HabitVisit(OrdinaryVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor)
        self.habit = None
        self.counts = {}

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        pieces, room_split=room_segments(clauses(raw.replace("’","'")), raw)
        last,self.habit=self.habit,None
        proposed=[]
        covered=set()
        i=0
        while i<len(pieces):
            part=pieces[i]
            next_part=pieces[i+1] if i+1<len(pieces) else ""
            nxt=_JOIN.sub("",next_part)
            if _INVITE.fullmatch(part) and (_OBLIGED.fullmatch(nxt) or _INVITE_REFUSAL.fullmatch(nxt.rstrip(".!"))):
                move=m("obligation","An invitation isn't a summons. Decline if you don't wish to go.",
                       "If you accept, let it be for a better reason than fear of seeming rude.",topic="invitation")
                proposed.append((i,move,(i,i+1)))
                i+=2
                continue
            original=_MATERIAL_LEAD.fullmatch(part.rstrip(".!"))
            correct=_MATERIAL.fullmatch(nxt.rstrip(".!"))
            if original and correct and original["old"].lower()!=correct["new"].lower():
                item=correct["new"].lower()
                proposed.append((i,m("material_change",f"{item.capitalize()}, then. That is a different proposition.",score=78),(i,i+1)))
                i+=2
                continue
            # Only the last salutation is eligible. "Good evening" followed by
            # a new request, an arrival, or a returning visitor remains a welcome.
            previous = pieces[i-1] if i else ""
            if (self.history and i == len(pieces)-1 and i
                    and _EVENING.fullmatch(part.rstrip(" ,.?!"))
                    and not part.endswith("?") and not previous.endswith("?")
                    and not _QUOTE.search(part) and not _QUOTE.search(previous)
                    and _EXIT_CUE.fullmatch(previous.rstrip(" ,.!"))):
                proposed.append((i-1,m("parting",*_COURTESY["parting"],score=82),(i-1,i)))
                i+=1
                continue
            # A salutation already offers entry. Admit the adjoining exact
            # permission question as the same move, not a second reply slot.
            if (_GREETING.fullmatch(part.rstrip(" ,.?!")) and not part.endswith("?")
                    and _ENTRY.fullmatch(next_part.strip()) and not _QUOTE.search(raw)):
                move = recognize(part, last)
                if move and move.key == "welcome":
                    proposed.append((i, move, (i,i+1)))
                    i += 2
                    continue
            move=recognize(part,last)
            # Bind an elliptical reason request to the actual preceding reply,
            # not merely the window topic (opening and shutting share it).
            if (move is None and last == "window" and len(pieces) == 1
                    and self.history and not _QUOTE.search(raw)
                    and re.fullmatch(r"(?:why|why only a little|why not all the way)\?", raw, re.I)
                    and self.history[-1][1] == "Certainly. Open it a little."):
                move = m("air_open_reason", "A little fresh air will do. I have no desire for a draught.", score=90)
            if move:
                proposed.append((i,move,(i,)))
            elif i and not _QUOTE.search(raw):
                name = _NAMED_ROOM_OBJECT.fullmatch(pieces[i-1].rstrip(".!"))
                point = _POINTED_ROOM_ASK.fullmatch(part)
                if name and point:
                    named = point["prefix"] + "the " + name["object"] + point["tail"]
                    move = recognize(named, None)
                    if move and move.key == "set_down":
                        proposed.append((i, move, (i-1,i)))
            i+=1
        # Privacy and a new focal question must win over any previous slot.
        veto = any(x[1].key in {"privacy","release","parting"} for x in proposed)
        if any(x[1].key=="privacy" for x in proposed):
            eligible={x[0] for x in proposed if x[1].key in {"family_news","loss"}}
            if eligible:
                proposed=[(idx,m("privacy_and_news","I am sorry to hear it. I shan't ask you to speak of it.",score=96),span+tuple(sorted(eligible)))
                          if move.key=="privacy" else (idx,move,span) for idx,move,span in proposed if idx not in eligible]
        if veto:
            proposed=[x for x in proposed if x[1].score>=80 or x[1].key=="thanks"]
        recent={reply for _,reply in self.history[-2:]}
        if not proposed:
            return super().turn(raw)
        chosen=[]
        for seq, move, span in sorted(proposed,key=lambda x:(-x[1].score,x[0])):
            if len(chosen)==2:
                break
            if any(x[1].key==move.key for x in chosen):
                # Same obligation/request repeated in this turn does not consume a reply slot.
                if move.key in {"parting","thanks","privacy","release"} or any(pieces[seq].casefold()==pieces[x[0]].casefold() for x in chosen):
                    covered.update(span)
                continue
            if move.key in {"weary","journey"} and any(x[1].key in {"seat","warm"} for x in chosen):
                covered.update(span)
                continue
            if move.key=="welcome" and any(x[1].key=="parting" for x in chosen):
                covered.update(span)
                continue
            if move.key in {"seat_accept","seat_decline","backchannel"} and any(x[1].score>=85 for x in chosen):
                continue
            lines=move.lines
            n=self.counts.get(move.key,0)
            line=next((lines[(n+j)%len(lines)] for j in range(len(lines)) if lines[(n+j)%len(lines)] not in recent),None)
            if (line is None and move.key in {"seat","warm","set_down","air_open","air_shut"}
                    and self.history and self.history[-1][0].casefold() != raw.casefold()):
                # A second object or a fresh room request is not unanswered
                # merely because both short permission phrasings were heard.
                line = lines[n % len(lines)]
            if line:
                chosen.append((seq,move,line))
                covered.update(span)
                self.counts[move.key]=n+1
        if not chosen:
            return super().turn(raw)
        # A direct question we did not parse must not be called a full answer.
        open_questions=[j for j,p in enumerate(pieces) if j not in covered and p.endswith("?")]
        chosen.sort(key=lambda x:x[0])
        if {x[1].key for x in chosen}=={"time","concern"}:
            speech="I have a moment. Tell me what you can."
        else:
            speech=" ".join(x[2] for x in chosen)
        if open_questions:
            speech+=(" As to the other question, I haven't an answer for you."
                     if any(x[1].score>=85 for x in chosen) else " I can't answer that question as it stands.")
        self.ordinary_topic=None
        self._last_gambit=None
        self._used_followups.clear()
        if not veto and not open_questions and all(j in covered for j in range(len(pieces))):
            self.habit=next((x[1].topic for x in reversed(chosen) if x[1].topic),None)
        active=next((x[1].d for x in reversed(chosen) if x[1].d),None)
        reply,trace=self._emit(raw,speech,active,"reviewed social habits",start)
        trace.update(route="habit",retrieved=["habit:"+x[1].key for x in chosen],
                     covered=sorted(covered),unhandled=[j for j in range(len(pieces)) if j not in covered],
                     active_habit=self.habit)
        if room_split:
            trace["segment_basis"] = "room-permission clauses"
        return reply,trace
