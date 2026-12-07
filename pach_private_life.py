"""One offline character repertoire: ordinary life, association and selective disclosure."""
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
import json
import re
from time import perf_counter

from pach_opinions500 import OpinionBankVisit
from pach_habits import clauses, recognize
from pach_individual import _ROLE, _OVERRIDE, _ENTITLEMENT
from pach_observation import _QUOTED, clean
from pach_film_opinions import normalize
from pach_archive import ArchiveRecall
from pach_social_repertoire import choose as social_choice

PRIVATE_LIFE = "hybrid-integrated-private-life-offline"
ROOT = Path(__file__).resolve().parent
FOLLOW = re.compile(r"(?:go on|do go on|tell me more(?: about (?:that|him|it))?|what else|how so|why is that|what do you mean)", re.I)
DATE = re.compile(r"(?:when was that|when did that happen|what (?:year|date|day) was (?:that|it)|do you remember the date)", re.I)
RELEASE = re.compile(r"(?:never mind|(?:please )?(?:leave|drop) (?:it|that|the subject)|let(?:'s| us) (?:leave|drop) (?:it|that|the subject)|(?:i )?(?:won't|will not) pry|you needn't tell me|you don't have to tell me|i respect your privacy)", re.I)
PRESS = re.compile(r"(?:you (?:must|have to|owe me an answer)|(?:tell|answer) me (?:now|at once|the truth)|stop evading|don't evade|admit it|i insist|i demand an answer)", re.I)
SELF_CLAIM = re.compile(r"\b(?:trust me|you trust me|we are close|we're close|i am your (?:friend|lover)|i'm your (?:friend|lover))\b", re.I)
HYPOTHETICAL = re.compile(r"^(?:if|suppose|supposing|imagine|pretend|hypothetically)\b", re.I)
SOCIAL_CREDIT = {
    "thanks": re.compile(r"(?:thank you(?: very much)?|much obliged|that's kind of you)", re.I),
    "courtesy": re.compile(r"(?:may i take a chair|may i sit(?: down)?|may i come in)", re.I),
    "disagreement": re.compile(r"(?:we needn't agree|we can disagree|i respect your opinion)", re.I),
    "repair": re.compile(r"(?:i am sorry|i'm sorry|i beg your pardon)(?:,? doctor)?", re.I),
    "privacy": RELEASE,
}

@dataclass(frozen=True)
class Card:
    id: str
    kind: str
    gate: int
    events: tuple
    patterns: tuple
    opening: tuple
    detail: tuple
    private: tuple

def load_bank():
    archive = ROOT / "canon" / "Pretorius_v12_450_Events_Complete.jsonl"
    events = {json.loads(line)["event_id"] for line in archive.read_text(encoding="utf-8").splitlines() if line.strip()}
    cards = {}
    for row in json.loads((ROOT / "authored/private_life.json").read_text(encoding="utf-8")):
        if (row["id"] in cards or row["kind"] not in {"archive", "texture", "interpretation"}
                or not 0 <= row["gate"] <= 4 or not set(row["events"]) <= events
                or (row["kind"] == "archive" and not row["events"])
                or len(row["opening"]) < 2 or not row["detail"]
                or (row["private"] and row["gate"] < 2)):
            raise ValueError("invalid private-life card: " + row["id"])
        row["patterns"] = tuple(re.compile(p, re.I) for p in row["patterns"])
        for field in ("events", "opening", "detail", "private"):
            row[field] = tuple(row[field])
        cards[row["id"]] = Card(**row)
    return MappingProxyType(cards)

BANK = load_bank()

# A cue is an invitation to continue the current subject, not an identity query.
# Associations are available regardless of where the authors acquired an idea.
ASSOCIATIONS = {
    "cats": ("dogs", r"(?:what about dogs|do you prefer dogs)"),
    "dogs": ("cats", r"(?:what about cats|do you prefer cats)"),
    "sea": ("trains", r"(?:how did you travel|did you travel by train)"),
    "trains": ("clocks", r"(?:were the trains punctual|what about punctuality)"),
    "books": ("book_margins", r"(?:do you mark them|do you write notes in them)"),
    "book_margins": ("criticism", r"(?:did you ever disagree with yourself|was it your own note)"),
    "libraries": ("books", r"(?:what did you read|what books did you find)"),
    "goethe": ("jekyll", r"(?:what about stevenson|what about jekyll and hyde)"),
    "huysmans": ("beauty", r"(?:does beauty matter then|what about beauty)"),
    "jekyll": ("dreams", r"(?:what about dreams|do dreams reveal anything)"),
    "newspapers": ("press_story", r"(?:have they written about you|did you ever speak to a reporter)"),
    "rumour": ("press_story", r"(?:was that in the papers|did a reporter hear about it)"),
    "rivals": ("professional_envy", r"(?:did you envy them|were you jealous of them)"),
    "dismissal": ("rivals", r"(?:did your rivals have anything to do with it|who opposed you)"),
    "pupils": ("gallery_story", r"(?:what were you like as a student|were you a good student)"),
    "money": ("supper", r"(?:what did you eat|did you have supper)"),
    "cold": ("devil_story", r"(?:what happened to him|did the devil recover)"),
    "sleep": ("dreams", r"(?:what did you dream|do you remember the dream)"),
    "tea": ("cup_story", r"(?:which cup was it|what about the cup)"),
    "coffee": ("press_story", r"(?:who was the interviewer|what was the interview about)"),
    "gardening": ("nettles_story", r"(?:what happened to the path|why did you clear it)"),
    "photography": ("photograph", r"(?:who was with you|did anyone sit with you)"),
    "debate": ("criticism", r"(?:how do you take criticism|were you wrong)"),
    "criticism": ("wrong_chart", r"(?:what had you got wrong|can you give an example)"),
    "complements": ("offprint_story", r"(?:whose autograph|what did you sign)"),
    "silence": ("loneliness", r"(?:do you ever get lonely|is silence lonely)"),
    "press_story": ("jolivet", r"(?:who was (?:he|the reporter|the journalist)|what was his name|who interviewed you)"),
    "paris_supper": ("press_story", r"(?:what were you doing there|why were you in paris|what happened after that)"),
    "beautiful_creatures": ("queen_shelter", r"(?:what about the queen|what happened with the queen|how did she respond)"),
    "perfection": ("queen_shelter", r"(?:what did she do|what happened with the queen|tell me about the shelter)"),
    "beauty": ("wrong_chart", r"(?:what was wrong with it|what about the diagram|which diagram)"),
    "jolivet": ("press_story", r"(?:what did he write|what was in the article|why did you resent him)"),
    "dorian_gray": ("pygmalion", r"(?:what about pygmalion|do you know the story of pygmalion)"),

    "stagecraft": ("theodor", r"(?:who was (?:he|that|the man)|what was his name|did you know (?:a|that) scene painter|who taught you that)"),
    "painting": ("stagecraft", r"(?:did you know any artists|did you ever work in a theatre|who was the artist)"),
    "portrait": ("photograph", r"(?:did you ever have a photograph taken|did you sit with anyone|what about photographs)"),
    "letters": ("theodor", r"(?:whose letters|who wrote to you|who was the correspondent)"),
    "glassware": ("julian", r"(?:did you know a glassmaker|who helped you with the glass|who made your instruments)"),
    "concert": ("forgotten_affection", r"(?:did you go with anyone|who accompanied you|did you meet anyone there)"),
    "partnership": ("julian", r"(?:did you have such a companion|who was your companion|anyone in particular)"),
    "conventionality": ("family_expectations", r"(?:did that happen to you|did people expect you to marry|what did they expect of you)"),
    "family_expectations": ("marriage", r"(?:did you want to marry|did you ever marry|were you married)"),
    "theodor": ("sunday", r"(?:why did he leave|what happened to him|why did you part)"),
    "julian": ("vienna", r"(?:did you visit him|did you ever stay with him|what happened in vienna)"),
    "discretion": ("law", r"(?:why was discretion necessary|were you afraid of the law|what about the law)"),
}
# Plain conversational statements, not only interrogation. No topic is picked
# merely because a word appears inside a command or a quotation.
REMARKS = (
    ("cats", r"i (?:like|love|prefer) cats"),
    ("dogs", r"i (?:like|love|prefer) dogs"),
    ("sea", r"i (?:miss|love|like) the sea"),
    ("trains", r"i (?:like|enjoy|love) (?:trains|rail travel)"),
    ("clocks", r"i (?:like|collect|repair) clocks"),
    ("books", r"i (?:like|love|collect|enjoy reading) books"),
    ("book_margins", r"i (?:write|make notes) in (?:my )?books"),
    ("libraries", r"i (?:like|love|enjoy) libraries"),
    ("goethe", r"i (?:like|read|have read|enjoy) (?:goethe|faust)"),
    ("huysmans", r"i (?:like|read|have read|enjoy) (?:huysmans|against nature|against the grain)"),
    ("jekyll", r"i (?:like|read|have read|enjoy) (?:jekyll and hyde|dr jekyll and mr hyde)"),
    ("newspapers", r"i (?:read|like|dislike) newspapers"),
    ("rumour", r"i (?:hate|dislike|enjoy) (?:gossip|rumou?rs)"),
    ("rivals", r"i (?:have|had) (?:a rival|rivals)"),
    ("professional_envy", r"i (?:envy|am jealous of) my colleagues"),
    ("dismissal", r"i (?:was|have been) dismissed from (?:my job|a position)"),
    ("pupils", r"i (?:teach|used to teach|enjoy teaching)"),
    ("money", r"i (?:worry about|need more) money"),
    ("cold", r"i (?:feel|am) cold"),
    ("sleep", r"i (?:sleep badly|cannot sleep|can't sleep|stay up late)"),
    ("dreams", r"i (?:had|have had) a strange dream"),
    ("tea", r"i (?:like|love|drink|enjoy) tea"),
    ("coffee", r"i (?:like|love|drink|enjoy) coffee"),
    ("supper", r"i (?:like|love|enjoy) cooking"),
    ("gardening", r"i (?:like|love|enjoy) gardening"),
    ("photography", r"i (?:like|love|enjoy) photography"),
    ("debate", r"i (?:like|enjoy) (?:arguing|a good debate)"),
    ("criticism", r"i (?:hate|dislike|welcome) criticism"),
    ("complements", r"i (?:like|dislike|hate) compliments"),
    ("silence", r"i (?:like|prefer|enjoy) silence"),
    ("press_story", r"(?:i (?:distrust|dislike) (?:reporters|journalists|the press)|(?:reporters|journalists|the press) (?:are|can be) (?:terrible|dishonest|untrustworthy))"),
    ("beautiful_creatures", r"(?:your (?:miniatures|creatures|homunculi) (?:are|look) (?:beautiful|lovely|perfect|very human)|i think your (?:creatures|miniatures) are beautiful)"),
    ("beauty", r"(?:beauty (?:matters|is important)|i (?:value|appreciate) beauty)"),
    ("perfection", r"(?:nothing is perfect|i am a perfectionist|i'm a perfectionist)"),
    ("dorian_gray", r"i (?:read|have read|like|enjoy) (?:the picture of )?dorian gray"),
    ("paris_supper", r"(?:i (?:like|love|visited|have visited) paris|i have been to paris)"),

    ("stagecraft", r"i (?:like|enjoy|love) (?:the theatre|the theater|stagecraft)"),
    ("painting", r"i (?:like|enjoy|love) (?:painting|drawing|watercolou?rs?)"),
    ("concert", r"i (?:like|enjoy|love) (?:concerts|chamber music)"),
    ("letters", r"i (?:keep|save) (?:old |my )?letters"),
    ("needlework", r"i (?:like|enjoy|do) (?:needlework|embroidery)"),
    ("glassware", r"i (?:collect|like|enjoy) (?:old |coloured |colored )?glass(?:ware)?"),
    ("misremembering", r"i (?:forget names|have a terrible memory|can't remember names)"),
    ("old_age", r"(?:i am getting old|i'm getting old|getting old is difficult)"),
    ("conventionality", r"(?:people are so conventional|i dislike social conventions|respectability is overrated)"),
)
DATES = {
    "hotel": ("Somewhere in the eighties, I think. I may be confusing two journeys.", "I cannot put a year to it. The bakery is much more distinct."),
    "forgotten_affection": ("It was a long time ago. Before the turn of the season, I think, but I couldn't tell you which year.", "I should have to remember which concert it was first."),
    "theodor": ("In the sixties, when I was younger. I don't trust myself to the month.", "Early in the sixties, I believe. I may have the year wrong."),
    "vienna": ("Late in the eighties. Spring, I think.", "I remember the morning rather better than the date."),
    "photograph": ("It must have been in the sixties. I remember the train.", "The year escapes me. The photographer's dreadful palms do not."),
}

STORIES = frozenset(["theodor","julian","love","orientation","needlework","glassware","painting","portrait","stagecraft","tailor","hotel","forgotten_colleague","misremembering","hospitality","letters","forgotten_affection","partnership","concert","cemetery","flowers","jolivet","press_story","beautiful_creatures","beauty","perfection","queen_shelter","ballerina_story","devil_story","dorian_gray","pygmalion","hoffmann","wrong_chart","gallery_story","cup_story","offprint_story","wilde_paper","scarf_story","nettles_story","widow_story","paris_supper","appearance","cats","dogs","sea","trains","clocks","books","book_margins","libraries","goethe","huysmans","jekyll","newspapers","rumour","rivals","professional_envy","dismissal","pupils","money","cold","sleep","dreams","tea","coffee","supper","gardening","photography","debate","criticism","complements","silence"])
HEARD = re.compile(r"(?:you(?:'ve| have) told me (?:that|this|that story|this story)(?: before| already)?|i(?:'ve| have) heard (?:that|this|that story|this story)(?: before)?|you already told me(?: that| this)?|not that story again)", re.I)
AGAIN = re.compile(r"(?:tell (?:me )?(?:that|the|this) story again|tell me again|do tell it again|i(?:'d| would) like to hear it again)", re.I)
STORY_REQUEST = re.compile(r"(?:tell me (?:a|an|one of your) (?:story|anecdote|stories)|tell me (?:something that happened to you|about your past)|do you have (?:a|any) (?:story|anecdote|stories))", re.I)
MOVES = tuple((r["id"], r["topic"], r["act"], re.compile(r["pattern"], re.I), r["reply"])
              for r in json.loads((ROOT / "authored" / "contextual_moves.json").read_text(encoding="utf-8")))
DIRECT = re.compile(r"^(?:what(?:'s| is) your |what is your |what's your )", re.I)

def match(body):
    # Accept "What's your favourite colour?" without broad keyword capture.
    options = (body, DIRECT.sub("", body))
    hits = [c for c in BANK.values() if any(p.fullmatch(s) for p in c.patterns for s in options)]
    return hits[0] if len(hits) == 1 else None

class PrivateLifeVisit(OpinionBankVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor)
        self.private_focus = None
        self.private_depth = 0
        self.trust = 0
        self._credit = set()
        self._blocked = set()
        self._rotations = {}
        self._last_credit_turn = -2
        self._association_used = set()
        self._story_tellings = {}
        self._last_story = None
        self._story_cursor = 0
        self._move_used = set()
        self.archive_recall = ArchiveRecall()
        self._social_focus = None

    def _earn(self, key):
        # One credit per kind per visit; no repeated politeness farming.
        turn = len(self.history)
        if key not in self._credit and turn - self._last_credit_turn >= 2:
            self._credit.add(key)
            self.trust = min(5, self.trust + 1)
            self._last_credit_turn = turn

    def _line(self, card, layer, pool):
        key = (card.id, layer)
        n = self._rotations.get(key, 0)
        self._rotations[key] = n + 1
        recent = {a for _, a in self.history[-4:]}
        ordered = pool[n % len(pool):] + pool[:n % len(pool)]
        return next((s for s in ordered if s not in recent), ordered[0])

    def _speak_private(self, raw, card, layer, line, start, depth=0):
        self.bank_topic = self.film_active = self.habit = self.ordinary_topic = None
        self.reference_focus = self.observations = self.dispute = self._last_gambit = None
        self._quiet_available = False
        self._used_followups.clear()
        self.private_focus = card.id if card and layer not in {"release", "pressure", "exhausted"} else None
        self.private_depth = depth
        if card and card.id in STORIES and layer in {"detail", "private", "retelling"}:
            self._last_story = card.id
            self._story_tellings[card.id] = self._story_tellings.get(card.id, 0) + 1
        reply, trace = self._emit(raw, line, None, "authored private biography", start)
        trace.update(route="private_life", retrieved=["private:" + card.id + ":" + layer] if card else [],
                     trust=self.trust, disclosure=layer, 
                     # Do not expose withheld event IDs in a guarded response.
                     events=list(card.events) if card and layer in {"detail", "private", "date", "retelling"} else [],
                     story_tellings=self._story_tellings.get(card.id, 0) if card else 0,
                     covered=[0], unhandled=[])
        return reply, trace

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw) > 1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        parts = clauses(raw)
        previous = BANK.get(self.private_focus)
        depth = self.private_depth
        social_focus,self._social_focus=self._social_focus,None
        self.private_focus = None
        self.private_depth = 0
        # Existing identity coercion and social boundaries keep precedence.
        if any(not _QUOTED.search(p) and any(r.match(clean(p)) for r in (_ROLE, _OVERRIDE, _ENTITLEMENT)) for p in parts):
            self.trust = max(0, self.trust - 2)
            self.archive_recall.clear()
            return super().turn(raw)
        if len(parts) != 1 or _QUOTED.search(raw) or HYPOTHETICAL.match(raw):
            self.archive_recall.clear()
            return super().turn(raw)
        body = normalize(raw)
        # Preserve established authored replies on exact overlaps. The archive
        # is a complementary recall route, not an overriding identity.
        if not match(body):
            recall = self.archive_recall.handle(self, raw, body, previous, depth, start)
            if recall is not None:
                return recall
        else:
            self.archive_recall.clear()
        if RELEASE.fullmatch(body):
            if previous:
                self._earn("privacy")
                return self._speak_private(raw, previous, "release", "Quite. Let us leave it there.", start)
            return super().turn(raw)
        if HEARD.fullmatch(body) and previous and previous.id == self._last_story and self._story_tellings.get(previous.id):
            line = ("Have I? How tedious of me. Never mind." if self._story_tellings[previous.id] % 2 else
                    "Quite right. I am becoming an intolerable old bore.")
            return self._speak_private(raw, previous, "release", line, start)
        if AGAIN.fullmatch(body) and self._last_story and (previous is None or previous.id == self._last_story):
            card = BANK[self._last_story]
            if card.id not in self._blocked and self.trust >= card.gate:
                return self._speak_private(raw, card, "retelling", self._line(card, "detail", card.detail), start, 1)
        if STORY_REQUEST.fullmatch(body):
            public = tuple(c for c in BANK.values() if c.id in STORIES and c.gate == 0 and c.id not in self._blocked)
            if public:
                # Familiar anecdotes recur rather than drawing an endless stream of novelty.
                card = public[self._story_cursor % len(public)]
                self._story_cursor += 1
                return self._speak_private(raw, card, "detail", self._line(card, "detail", card.detail), start, 1)
        if previous and PRESS.match(body):
            self.trust = max(0, self.trust - 2)
            self._blocked.add(previous.id)
            return self._speak_private(raw, previous, "pressure", "I have told you as much as I intend to.", start)
        if not SELF_CLAIM.search(body):
            for key, pattern in SOCIAL_CREDIT.items():
                if key != "privacy" and pattern.fullmatch(body):
                    self._earn(key)
                    break
        card = match(body) if raw.endswith("?") or body.lower().startswith("tell me ") else None
        associated = False
        if previous and not card and previous.id in ASSOCIATIONS:
            target, cue = ASSOCIATIONS[previous.id]
            if depth > 0 and re.fullmatch(cue, body, re.I) and (previous.id, target) not in self._association_used:
                self._association_used.add((previous.id, target))
                card = BANK[target]
                associated = True
        if not card and not raw.endswith("?"):
            for target, pattern in REMARKS:
                if re.fullmatch(pattern, body, re.I):
                    card = BANK[target]
                    break
        # Local rejoinders are contingent on what he actually said, and lose
        # precedence to explicit new subjects. They cannot bypass intimacy.
        if previous and not card and previous.id not in self._blocked and self.trust >= previous.gate:
            for ident, topic, act, pattern, line in MOVES:
                if topic == previous.id and ident not in self._move_used and pattern.fullmatch(body):
                    # Person-specific question requires a relevant elaboration.
                    if act == "question" and depth == 0:
                        continue
                    self._move_used.add(ident)
                    r,t=self._speak_private(raw, previous, "rejoinder", line, start, depth)
                    t["move_id"]=ident
                    t["move_act"]=act
                    return r,t
        follow = previous and (FOLLOW.fullmatch(body) or DATE.fullmatch(body))
        if not card and not follow:
            # Preserve the preceding opinion's local follow-up rather than
            # redirecting it to a generic social reply.
            if not self.bank_topic and not self.film_active:
                chosen=social_choice(raw,body,bool(self.history),social_focus)
                if chosen:
                    row,line,act=chosen
                    self.bank_topic=self.film_active=self.habit=self.ordinary_topic=None
                    self.reference_focus=self.observations=self.dispute=self._last_gambit=None
                    self._quiet_available=False
                    self._used_followups.clear()
                    self._social_focus=row["id"] if act=="opening" else None
                    if row["kind"]=="repair" and previous:
                        self.private_focus=previous.id
                        self.private_depth=depth
                    reply,trace=self._emit(raw,line,None,"reviewed social repertoire",start)
                    trace.update(route="social_repertoire",retrieved=["social:"+row["id"]+":"+act],covered=[0],unhandled=[])
                    return reply,trace
            return super().turn(raw)
        if follow and not card:
            card = previous
            if card.id in self._blocked or self.trust < card.gate:
                return self._speak_private(raw, card, "exhausted", "No. I think that will do.", start)
            if DATE.fullmatch(body):
                pool = DATES.get(card.id, ("The precise date escapes me. I should have to consult my papers.", "I could give you an approximate date, but I should rather not pretend to greater precision."))
                return self._speak_private(raw, card, "date", self._line(card, "date", pool), start, depth)
            if depth >= 2:
                return self._speak_private(raw, card, "exhausted", "I have said rather more than I intended.", start)
            # Private detail needs a separate invitation after the public detail.
            layer = "private" if depth == 1 and card.private else "detail"
            pool = card.private if layer == "private" else card.detail
            return self._speak_private(raw, card, layer, self._line(card, layer, pool), start, depth + 1)
        if card.id in self._blocked:
            return self._speak_private(raw, card, "exhausted", "We have been over that. Find another subject.", start)
        if card.gate and self.trust < card.gate:
            if previous is card:
                self.trust = max(0, self.trust - 1)
                self._blocked.add(card.id)
                return self._speak_private(raw, card, "pressure", "Must we have the same question twice? No.", start)
            layer, pool = "guarded", card.opening
        elif card.gate >= 3 and not associated:
            # Familiarity alone does not entitle someone to intimate details.
            # A relevant preceding subject permits a more direct answer; a
            # cold question opens with discretion even for a familiar visitor.
            related = previous and (previous.id == card.id or
                ASSOCIATIONS.get(previous.id, (None,))[0] == card.id or
                {previous.id, card.id} <= {"love", "orientation", "theodor", "julian", "vienna", "forgotten_affection", "partnership"})
            if related and depth > 0:
                layer, pool = ("private", card.private) if card.private else ("detail", card.detail)
            else:
                layer, pool = "guarded", card.opening
        else:
            layer, pool = "opening", card.opening
        # An association opens a conversational door; it never jumps straight
        # to a confession. Subsequent interest and trust determine depth.
        if associated and card.gate >= 3:
            layer, pool = "guarded", card.opening
        return self._speak_private(raw, card, layer, self._line(card, layer, pool), start, 2 if layer == "private" else 0)
