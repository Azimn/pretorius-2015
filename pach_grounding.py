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
_REPORT = re.compile(r"(?:i (?:am|have been|'ve been) (?:conducting|carrying out|doing|performing|running) (?:some |a series of )?(?:tests|experiments|trials)|i (?:am|have been|'ve been) (?:experimenting|working)) (?:on|with|involving) " + _SCIENCE)
_RESULT = re.compile(r"(?:the |my )?(?:results?|readings?|observations?) (?:keep changing|vary (?:from trial to trial|each time)|(?:are|were) (?:different|inconsistent|unreliable)(?: each time| from trial to trial)?)")
_FIX = re.compile(r"(?:i (?:changed|replaced|adjusted|checked|tested)|i have (?:changed|replaced|adjusted|checked|tested)) (?:the|my) (?:instrument|apparatus|equipment|gauge|thermometer|meter)")
_CORRECT = re.compile(r"(?:actually|no|rather)[, ]+(?:it was|i meant|i was working with) " + _SCIENCE + r"(?:,? not " + _SCIENCE.replace("?P<subject>", "?P<excluded>") + r")?")
_BOOK = re.compile(r"i (?:have|have been|'ve|'ve been|am) (?:reading|working through) (?P<subject>biographies|memoirs|detective stories|historical novels|scientific papers|poetry|plays|novels)")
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
    parts = clauses(raw)
    if not 1 <= len(parts) <= 2:
        return None
    hits = []
    for i, part in enumerate(parts):
        key = opinion(part)
        hit = Hit("opinion", BANK[key].speech, card=key, act="question") if key else report(part, previous, focus) if len(parts) == 1 else None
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
