"""Conservative public language grounding for the canonical offline visit.

Reuses original authored opinions. No visitor claims become Doctor beliefs,
no private material is retrieved, and no untrusted text is executed.
"""
from dataclasses import dataclass
import re
from pach_commons import surface, turn_signal
from pach_habits import clauses
from pach_identity_boundary import inspect
from pach_observation import _QUOTED
from pach_opinions500 import BANK, REJOINDERS, topic_key

# Independent envelopes apply to every card, not a list of test sentences.
ENVELOPES = (
    "What is your take on {}?",
    "What opinion have you formed of {}?",
    "How would you assess {}?",
    "What are your views regarding {}?",
    "Have you formed a view about {}?",
    "What attitude do you take toward {}?",
    "Would you give me your views on {}?",
    "How does {} strike you?",
)
_ENVELOPES = tuple(re.compile(re.escape(x.casefold()).replace(r"\{\}", r"(?P<subject>[^.?!;,:]{1,120})").replace(r"\?", ""))
                   for x in ENVELOPES)
_HONORIFIC = re.compile(r",?\s+(?:doctor(?: pretorius)?|sir)$")
# Only equivalence-preserving normalization for authored subject labels.
def subject_key(text):
    text = text.replace("’", "'")
    text = re.sub(r"\b(?:labelling|labeling)\b", "labeling", text.casefold())
    text = re.sub(r"\b(?:humour|honour|favour|behaviour)\b",
                  lambda m: m[0].replace("our", "or"), text)
    return topic_key(text)

def build_index(bank):
    index = {}
    for key, card in bank.items():
        index.setdefault(subject_key(card.topic), set()).add(key)
    return {key: next(iter(values)) for key, values in index.items() if len(values) == 1}

INDEX = build_index(BANK)
# Entire proposition shapes bind the participants, action and relevant relation.
# A noun appearing anywhere in a sentence is never enough.
_PROPOSITIONS = (
    ("a result no one can repeat", r"(?:is|would) (?:a|an) (?:result|finding|observation) (?:worthless|useless|untrustworthy|be worthless|be useless) if (?:no one|nobody|others) (?:can|could) (?:repeat|reproduce|replicate) it"),
    ("a result no one can repeat", r"(?:should|can) (?:one|we|a scientist) (?:trust|believe|accept) (?:a|an) (?:result|finding|observation) (?:that|which) (?:cannot|can't) be (?:repeated|reproduced|replicated)"),
    ("mistaking precision for accuracy", r"(?:does|can) (?:a|an) (?:precise|exact|very precise) (?:measurement|reading|figure) (?:necessarily )?(?:mean|prove|guarantee) (?:it is|that it is|that the result is) (?:correct|accurate|right)"),
    ("changing two things at once", r"(?:is it wise|is it sensible|is it advisable|ought one) to (?:change|alter|vary) (?:two|both|several) (?:variables|conditions|factors) (?:at once|together|in the same experiment)"),
    ("negative results", r"(?:should|ought|must) (?:we|one|a scientist) (?:keep|record|write down|preserve) (?:the |our )?(?:failed|negative|disappointing) (?:results|observations|findings)"),
    ("publication before replication", r"(?:should|ought) (?:one|we|a scientist) (?:publish|announce) (?:a|the|our) (?:finding|result|discovery) before (?:anyone|others|another scientist) (?:can|could|has had a chance to) (?:check|repeat|verify) it"),
    ("a method that works without an explanation", r"(?:can|should) (?:one|we) (?:use|trust|accept) (?:a|an) (?:method|technique|procedure) that works (?:without knowing why|even if we (?:do not|don't) understand it)"),
    ("a theory ahead of its evidence", r"(?:can|should) (?:a|an) (?:theory|hypothesis) (?:go|run|get) ahead of (?:the |its )?(?:evidence|proof)"),
    ("a pupil overtaking his teacher", r"(?:is|would it be) (?:a good thing|a failure|embarrassing|a disgrace) (?:if|when) (?:a|your) (?:pupil|student|apprentice) (?:surpasses|outdoes|overtakes) (?:his|her|their|the) (?:teacher|master|professor)"),
    ("confusing a creation with a possession", r"(?:does|should) (?:a|the) (?:maker|creator|inventor) (?:own|possess|have ownership of) (?:a|the) (?:being|creature|person) (?:he|she|they) (?:made|created)"),
    ("the right to refuse", r"(?:does|should) (?:a|the) (?:person|creature|being) have (?:the|a) right to (?:refuse|say no)"),
    ("a command phrased as a question", r"(?:is|can) (?:a|an) (?:order|command|demand) (?:still )?(?:be )?(?:an order|a command|a demand) (?:even )?if (?:it is|it's) (?:phrased|worded|put) as a question"),
    ("a book read twice", r"(?:is|would it be) (?:worth|worthwhile) (?:reading|rereading|re-reading) (?:a|the) (?:book|novel) (?:again|twice|a second time)"),
    ("a bad translation of a good book", r"(?:can|does) (?:a|an) (?:poor|bad|careless) translation (?:ruin|spoil|harm) (?:a|an) (?:good|excellent) (?:book|novel|work)"),
    ("a biography written to excuse its subject", r"(?:can|should) (?:one|we) trust (?:a|the) (?:biography|biographer) (?:that|who) (?:tries|sets out) to (?:excuse|defend|justify) (?:its|his|her|their) subject"),
    ("a villain made charming", r"(?:can|should) (?:a|an) (?:villain|antagonist) (?:be|seem) (?:charming|agreeable|likeable|likable)"),
    ("a companion who is comfortable with silence", r"(?:can|should) (?:two people|companions|friends) (?:sit|be|remain) (?:together )?in silence (?:without|and not feel) (?:awkwardness|awkward|uncomfortable)"),
    ("a favor that becomes a debt", r"(?:is|does) (?:a|an) (?:favor|favour|kindness) (?:become|turn into|still be) (?:a debt|an obligation) (?:when|if) (?:the giver|someone|one) expects (?:repayment|something in return)"),
    ("good intentions that hurt somebody", r"(?:do|can) good intentions (?:excuse|justify|make up for) (?:hurting|harming|injuring) (?:someone|somebody|another person)"),
    ("being remembered for one mistake", r"(?:is it fair|should one) to (?:judge|remember) (?:a|an) (?:person|man|woman) by (?:one|a single|their worst) mistake"),
)
_PROPOSITIONS = tuple((topic_key(key), re.compile(pattern)) for key, pattern in _PROPOSITIONS)
@dataclass(frozen=True)
class Focus:
    family: str
    subject: str
    spoken: str
    stage: str

@dataclass(frozen=True)
class Hit:
    key: str
    speech: str
    focus: Focus | None = None
    card: str | None = None
    act: str = "statement"

def safe(raw):
    return bool(raw.strip() and len(raw) <= 350 and not inspect(raw) and not _QUOTED.search(raw))

def opinion(raw):
    if not safe(raw) or not raw.rstrip().endswith("?"):
        return None
    body = _HONORIFIC.sub("", surface(raw))
    body = re.sub(r"^(?:well|pray|tell me|doctor(?: pretorius)?)[, ]+", "", body)
    candidates = set()
    for pattern in _ENVELOPES:
        m = pattern.fullmatch(body)
        if m:
            k = INDEX.get(subject_key(m["subject"]))
            if k:
                candidates.add(k)
    candidates.update(key for key, pattern in _PROPOSITIONS
                      if key in BANK and pattern.fullmatch(body))
    return next(iter(candidates)) if len(candidates) == 1 else None

# Visitor-owned reported subjects: limited domains, explicit clause roles.
# A frame is valid only while the actual previous spoken text matches it.
_SCIENCE = r"(?P<subject>(?:plants?|seeds?|flowers?|light|heat|magnets?|magnetism|electricity|crystals?|chemical reactions?|air pressure|sound|water|insects?|mould|mold))"
_REPORT = re.compile(r"(?:(?:i am|i have been|i've been) (?:conducting|carrying out|doing|performing|running) (?:some |a series of )?(?:tests|experiments|trials)|i (?:am|have been|'ve been) (?:experimenting|working)) (?:on|with|involving) " + _SCIENCE)
_RESULT = re.compile(r"(?:the |my )?(?:results?|readings?|observations?) (?:keep changing|vary (?:from trial to trial|each time)|(?:are|were) (?:different|inconsistent|unreliable)(?: each time| from trial to trial)?)")
_FIX = re.compile(r"(?:i (?:changed|replaced|adjusted|checked|tested)|i have (?:changed|replaced|adjusted|checked|tested)) (?:the|my) (?:instrument|apparatus|equipment|gauge|thermometer|meter)")
_CORRECT = re.compile(r"(?:actually|no|rather)[, ]+(?:it was|i meant|i was working with) " + _SCIENCE + r"(?:,? not " + _SCIENCE.replace("?P<subject>", "?P<excluded>") + r")?")
_BOOK = re.compile(r"(?:i have|i have been|i've|i've been|i am) (?:reading|working through) (?P<subject>biographies|memoirs|detective stories|historical novels|scientific papers|poetry|plays|novels)")
_BOOK_FOLLOW = re.compile(r"(?:i (?:particularly |especially )?(?:like|enjoy|prefer)|what interests me is) (?:the|their) (?:private lives|personal lives|private affairs)(?: of (?:the|these) people)?")
def report(raw, previous, focus):
    if not safe(raw) or "?" in raw:
        return None
    body = surface(raw)
    old = focus if focus and focus.spoken == previous else None
    if old and old.family == "experiment":
        m = _CORRECT.fullmatch(body)
        if m and (not m["excluded"] or m["excluded"] == old.subject):
            line = "I had the subject wrong, then. What have you observed so far?"
            return Hit("experiment_correction", line, Focus("experiment", m["subject"], line, "opening"), act="correction")
        if old.stage == "opening" and _RESULT.fullmatch(body):
            line = "Then the variation itself deserves examination. Have you checked the apparatus separately?"
            return Hit("experiment_variable", line, Focus("experiment", old.subject, line, "variation"))
        if old.stage == "variation" and _FIX.fullmatch(body):
            line = "Good. Now repeat the observation under the original conditions, or you won't know which change mattered."
            return Hit("experiment_control", line, Focus("experiment", old.subject, line, "control"))
    m = _REPORT.fullmatch(body)
    if m:
        line = "Indeed? What have you observed so far?"
        return Hit("experiment_report", line, Focus("experiment", m["subject"], line, "opening"))
    if old and old.family == "reading" and old.subject in {"biographies", "memoirs"} and _BOOK_FOLLOW.fullmatch(body):
        line = BANK["biography written to excuse its subject"].speech
        return Hit("biography_private", line, card="biography written to excuse its subject")
    m = _BOOK.fullmatch(body)
    if m:
        line = "What do you find most interesting about them?"
        return Hit("reading_report", line, Focus("reading", m["subject"], line, "opening"))
    return None

def resolve(raw, previous="", focus=None, previous_card=None):
    if not safe(raw) or turn_signal(raw) in {"release", "depart", "clarify"}:
        return None
    if previous_card in BANK and previous == BANK[previous_card].speech:
        act = ("why" if re.fullmatch(r"(?:why exactly|what leads you to that conclusion|what is your reason for saying so)", surface(raw))
               else "challenge" if re.fullmatch(r"(?:i am not persuaded|i'm not persuaded|i cannot agree with that conclusion|i find that difficult to accept)", surface(raw)) else None)
        if act and (previous_card, act) in REJOINDERS:
            return (Hit("opinion_" + act, REJOINDERS[(previous_card, act)], card=previous_card, act=act),)
    relation = relational_report(raw, previous, focus)
    if relation:
        return relation
    parts = clauses(raw)
    if not 1 <= len(parts) <= 2:
        return None
    hits = []
    for i, part in enumerate(parts):
        key = opinion(part)
        hit = Hit("opinion", BANK[key].speech, card=key, act="question") if key else (report(part, previous, focus) or domain_report(part, previous, focus)) if len(parts) == 1 else None
        if hit is None:
            return None # no partial match masquerades as complete understanding
        hits.append(hit)
    if len({h.speech for h in hits}) != len(hits):
        return None
    return tuple(hits)

def verified_card(spoken, trace):
    if trace.get("route") not in {"opinion500", "grounded_public"}:
        return None
    # Exact public content, not a substring of a private disclosure.
    return next((key for key, card in BANK.items() if card.speech == spoken), None)

# Reusable domain registry: finite referent vocabulary, explicit speaker
# ownership, ordered reply stages, and exact prior-speech licensing.
@dataclass(frozen=True)
class Domain:
    name: str
    subjects: str
    opening: str
    line: str
    continuation: str
    response: str
    next_stage: str

DOMAINS = (
    Domain("craft", r"clock|watch|camera|sewing machine|violin|piano|lamp|lock",
           r"i (?:am|have been) (?:trying to (?:repair|mend|fix)|repairing|mending) (?:my|a|the) {subject}",
           "What seems to be the trouble with it?",
           r"(?:it (?:will not|won't) (?:work|start|move|run)|i (?:cannot|can't) find (?:the fault|what is wrong))",
           "Then establish which part still works before you take the whole thing to pieces.", "diagnosis"),
    Domain("music", r"violin|piano|cello|flute|organ|clarinet|guitar",
           r"i (?:am learning|have been learning|have started learning) to play (?:the )?{subject}",
           "How do you find it? More difficult than you expected?",
           r"(?:yes[, ]+)?(?:it is|it's|i find it) (?:rather |quite |very )?(?:difficult|frustrating|hard)",
           "Good. A little difficulty is not an argument against an occupation. Do you have a competent teacher?", "practice"),
    Domain("art", r"portrait|landscape|painting|drawing|sketch|engraving",
           r"i (?:am working on|have been working on|am making|am finishing) (?:a|an|my) {subject}",
           "What has been the most troublesome part of it?",
           r"(?:i (?:cannot|can't) get|i am struggling with) (?:the|my) (?:proportions|perspective|light|shadows|likeness)",
           "Then attend to that particular difficulty. Making the whole thing prettier will not necessarily put it right.", "technique"),
    Domain("garden", r"roses|orchids|violets|ferns|tulips|tomatoes|herbs|seedlings",
           r"i (?:am|have been) (?:growing|trying to grow|cultivating) {subject}",
           "And how do they prosper?",
           r"(?:they (?:are not|aren't) (?:growing|flowering|doing well)|they (?:keep dying|are wilting|will not bloom|won't bloom))",
           "Something about their circumstances is evidently unsuitable. I would alter one condition at a time.", "conditions"),
    Domain("work", r"colleague|coworker|co-worker|supervisor|employer|teacher|partner",
           r"i (?:am having|have been having|have had) (?:trouble|difficulties|a disagreement) with my {subject}",
           "What is the point of disagreement?",
           r"(?:he|she|they) (?:will not|won't|refuses? to) (?:listen|admit (?:a|the) mistake|consider (?:my|the) evidence)",
           "An obstinate person can be a useful adversary, provided one distinguishes the evidence from the quarrel.", "conflict"),
    Domain("travel", r"train|carriage|coach|omnibus|bus|ferry",
           r"i (?:missed|have missed|had missed) (?:my|the|a) {subject}(?: (?:today|yesterday|this morning))?",
           "How long were you obliged to wait?",
           r"i (?:had to wait|waited) (?:for )?(?:an hour|half an hour|two hours|three hours|quite a while|a long time)",
           "An inconvenient interruption. I hope the next conveyance was worth the wait.", "delay"),
    Domain("writing", r"novel|letter|essay|article|poem|play|book",
           r"i (?:am writing|have been writing|am working on) (?:a|an|my) {subject}",
           "And are you satisfied with what you have written so far?",
           r"(?:no[, ]+)?(?:i (?:cannot|can't) finish it|i (?:am|'m) not satisfied with it|i (?:keep revising|keep rewriting) it)",
           "One can revise a thing indefinitely. Decide what is actually wrong with it before you begin again.", "revision"),
    Domain("social", r"friend|neighbor|neighbour|sister|brother|cousin|acquaintance",
           r"i (?:have been|am) (?:arguing|quarrelling|quarreling) with my {subject}",
           "About anything of consequence?",
           r"(?:we (?:disagree|quarrel|argue) about|it is about) (?:money|work|a promise|an old grievance|a misunderstanding)",
           "Then the subject and the person are two different difficulties. I should not confuse them.", "dispute"),
)
def domain_open(raw):
    body = surface(raw)
    if not safe(raw) or "?" in raw:
        return None
    # Contractions expand only at the first-person subject; preserve polarity.
    body = re.sub(r"^i've\b", "i have", body)
    body = re.sub(r"^i'm\b", "i am", body)
    found=[]
    for d in DOMAINS:
        m=re.fullmatch(d.opening.format(subject="(?P<subject>"+d.subjects+")"),body)
        if m:
            found.append(Hit(d.name+"_report", d.line, Focus(d.name,m["subject"],d.line,"opening")))
    return found[0] if len(found)==1 else None

def domain_follow(raw, previous, focus):
    if not safe(raw) or "?" in raw or not focus or focus.spoken != previous:
        return None
    d=next((d for d in DOMAINS if d.name==focus.family),None)
    if not d:
        return None
    body=surface(raw)
    correction=re.fullmatch(r"(?:actually|no|rather)[, ]+(?:it was|i meant|it is) (?P<subject>"+d.subjects+r")(?:,? not (?P<excluded>"+d.subjects+r"))?",body)
    if correction and (not correction["excluded"] or correction["excluded"]==focus.subject):
        line="I misunderstood you. "+d.line
        return Hit(d.name+"_correction",line,Focus(d.name,correction["subject"],line,"opening"),act="correction")
    if focus.stage=="opening" and re.fullmatch(d.continuation,body):
        return Hit(d.name+"_continuation",d.response,Focus(d.name,focus.subject,d.response,d.next_stage))
    return None

def domain_report(raw, previous, focus):
    return domain_follow(raw,previous,focus) or domain_open(raw)

# Cross-domain relational grammar. Parse the evidence relation independently
# of the topic and keep reported claims separate from observed facts.
_NOUN = r"(?:[a-z][a-z'-]{0,23} ){0,3}[a-z][a-z'-]{0,23}"
_EVIDENCE = re.compile(r"(?:to be clear[, ]+)?(?:the )?only evidence i have is (?:a|the) (?P<medium>picture|photograph|drawing|letter|note|account|report|statement)(?: (?:he|she|they|someone|a stranger) (?:sent|gave|showed|told) me)?(?:,? not (?:a|an) (?:demonstration|observation|experiment|test))?")
_PHOTO = re.compile(r"(?:the|a) (?P<medium>photograph|picture|drawing|image) (?:shows|depicts) (?:a|an|the) (?P<object>"+_NOUN+r")")
_PROOF = re.compile(r"(?:what (?:sort|kind) of (?:proof|evidence) would (?:establish|show|prove)|how would you (?:establish|prove|test|verify)) what (?:the|that) (?P<object>"+_NOUN+r") does")
_COMPARE = re.compile(r"(?:i|we) (?P<verb>printed|tested|tried|used|placed|put|measured|weighed) (?:the )?same (?P<object>"+_NOUN+r"?) (?:side by side )?(?:on|in|with|under) two (?:sorts|kinds|types) of (?P<condition>"+_NOUN+r")")
_DIFFERENT = re.compile(r"(?:only (?:the|one) (?P<variant>"+_NOUN+r") (?:looked|appeared|became|turned) (?P<attribute>"+_NOUN+r")|(?:the|one) (?P<other>"+_NOUN+r") (?:worked|failed|changed|reacted) (?:but|while) (?:the|one) (?:other|second) (?:did not|didn't))")
_SOURCE = re.compile(r"(?:i (?:only |merely )?(?:heard|learned|read) (?:that|of) .+? (?:from|in) (?:a|an|my|the) (?P<source>friend|colleague|neighbou?r|letter|newspaper|book|report)|(?:a|my|the) (?P<person>friend|colleague|neighbou?r|witness|customer|visitor|acquaintance) (?:said|claimed|told me) (?:that )?(?P<claim>there (?:was|is) .{1,80}|(?:he|she|they) (?:saw|heard|noticed) .{1,80}))")
_FIRSTHAND = re.compile(r"(?:i (?:saw|heard|observed|noticed) (?:it|that) myself|yes[, ]+i (?:saw|heard|observed|noticed) (?:it|that) myself)")
_SECONDHAND = re.compile(r"(?:no[, ]+)?i (?:did not|didn't) (?:see|hear|observe) (?:it|that) myself|(?:he|she|they) (?:only |merely )?told me (?:about it|that)")

def comparable_condition(condition, variant):
    # The outcome must name the varied medium, not an unrelated object.
    a, b = condition.split()[-1], variant.split()[-1]
    return a == b or {a, b} <= {"paper", "sheet", "sheets"} or a.rstrip("s") == b.rstrip("s")

def relational_report(raw, previous, focus):
    if not safe(raw):
        return None
    parts=clauses(raw)
    if len(parts)==2:
        a,b=(surface(p) for p in parts)
        image, proof=_PHOTO.fullmatch(a), _PROOF.fullmatch(b)
        if image and proof and parts[1].endswith('?') and image['object']==proof['object']:
            line="A picture tells us how the thing appears, not what it does. I should like to see it operating under conditions that can be repeated."
            return (Hit('evidence_function',line,Focus('evidence',image['object'],line,'proof'),act='question'),)
        compare, result=_COMPARE.fullmatch(a),_DIFFERENT.fullmatch(b)
        if compare and result and comparable_condition(compare['condition'], result['variant'] or result['other']) and not any(p.endswith('?') for p in parts):
            line="That comparison is worth preserving. You kept one thing the same and obtained a difference. Can you repeat it under the same conditions?"
            return (Hit('comparative_observation',line,Focus('comparison',compare['object'].removesuffix(" side by side"),line,'repeat')),)
        return None
    if len(parts)!=1 or raw.rstrip().endswith('?'):
        return None
    body=surface(raw)
    if focus and focus.spoken==previous and focus.family=='reported_claim':
        if _FIRSTHAND.fullmatch(body):
            line="Then distinguish what you actually observed from what you concluded about it. They are not necessarily the same thing."
            return (Hit('source_firsthand',line,Focus('reported_claim',focus.subject,line,'observed')),)
        if _SECONDHAND.fullmatch(body):
            line="Then we have a report, not an observation of our own. I should prefer to hear from the witness."
            return (Hit('source_secondhand',line,Focus('reported_claim',focus.subject,line,'hearsay')),)
    evidence=_EVIDENCE.fullmatch(body)
    if evidence:
        line="A piece of evidence, certainly. But the medium is not the event itself. What would verify it independently?"
        return (Hit('evidence_medium',line,Focus('evidence',evidence['medium'],line,'limited')),)
    source=_SOURCE.fullmatch(body)
    if source:
        line="An interesting report. Did you observe it yourself, or are you relying on that account?"
        return (Hit('source_report',line,Focus('reported_claim',source['source'] or source['person'],line,'provenance')),)
    return None
