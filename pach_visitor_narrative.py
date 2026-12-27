"""Compositional visitor anecdote recognition, with scoped continuations.

A finite grammar accepts new combinations of people, occupations and events.
It never invents the visitor's motives, the outcome, or a recollection of its
own. The only stored data is the immediately preceding conversational frame.
"""
import re
from dataclasses import dataclass
from pach_conversation_access import normal
from pach_identity_boundary import inspect as inspect_identity
from pach_observation import _QUOTED
from pach_narrative_reactions import specific_reaction, LOAN_PURPOSE
from pach import _REPORT
from pach_narration import noun

PERSON = r"(?:my (?:old |former |young )?(?:friend|neighbou?r|brother|sister|father|mother|uncle|aunt|cousin|colleague|teacher|employer|landlord|wife|husband|son|daughter|doctor)|a (?:friend|neighbou?r|colleague|teacher|doctor|bookseller|merchant|gentleman|lady) (?:of mine|i know)|one of my (?:friends|colleagues|neighbou?rs|customers|relatives))"
PLACE = r"(?:the (?:station|market|theatre|theater|shop|library|church|inn|hotel|museum|hospital|university|village|garden|post office|concert|exhibition)|a (?:station|market|theatre|shop|library|church|hotel|museum|concert|exhibition))"
TIME = r"(?: (?:yesterday|last night|last week|this morning|this afternoon|a few days ago|recently|on sunday|on monday))?"
# Every family is bounded by the actual verb and its complement; there is
# no catch-all that classifies a random first-person sentence as understood.
@dataclass(frozen=True)
class Frame:
    key: str
    pattern: re.Pattern
    replies: tuple
    continuation: re.Pattern
    followups: tuple

def frame(key, pattern, replies, follow, followups):
    return Frame(key, re.compile(pattern), tuple(replies), re.compile(follow), tuple(followups))

FRAMES = (
    # The existing report admission path, not a second memory recognizer,
    # must authorize this frame. Historical NarrativeVisit remains unchanged.
    frame("visitor_borrow", _REPORT.pattern.removesuffix(r"\."),
          ("Indeed? What did you need it for?",
           "I am curious. What use had you in mind for it?"),
          LOAN_PURPOSE,
          ("I hope it answers the purpose.", "A useful thing, if it serves your purpose.")),
    frame("unexpected_meeting", rf"i (?:ran into|came across|encountered|met|happened to meet) (?P<person>{PERSON})(?: (?:at|in|outside) {PLACE})?{TIME}",
          ("A chance meeting can be considerably more interesting than an appointment. Had you seen this person recently?",
           "What an agreeable interruption, I hope. Had it been a long time since you last met?"),
          r"(?:yes,? )?(?:it (?:has|had) been|i (?:have|had) not seen (?:him|her|them) for) (?:years|months|a long time|ages|[a-z]+ years)",
          ("Then you had a rather considerable interval to account for. Did you find much had changed?",
           "Time can make an acquaintance unexpectedly unfamiliar.")),
    frame("dispute", rf"i (?:had|have had) (?:a|an) (?:rather |quite |very )?(?:(?:unpleasant|heated|serious|minor|bitter|awkward) )?(?:argument|disagreement|dispute|quarrel) with (?P<person>{PERSON})(?: about (?:money|work|politics|religion|a book|a letter|an inheritance|a business matter))?{TIME}",
          ("An argument need not be a calamity. Was it a disagreement about the subject itself, or about the manner in which it was discussed?",
           "I hope there was at least something worth disagreeing about. What became of the affair?"),
          r"(?:it was|i think it was|mostly) (?:the manner|the way (?:he|she|they) spoke|the subject|the tone|a misunderstanding)",
          ("There is a considerable difference between disputing a proposition and taking offence at the person who advances it.",
           "A misunderstanding is occasionally rather harder to resolve than a genuine difference of opinion.")),
    frame("unexpected_letter", rf"i (?:received|got|had|have received) (?:a|an) (?:rather |quite |very )?(?:strange|odd|unexpected|peculiar|curious) letter from (?P<person>{PERSON}){TIME}",
          ("An unexpected letter. That is a most effective means of interrupting an afternoon. Was it the correspondent or the contents that surprised you?",
           "Indeed? I find a letter can alter the complexion of an entire day. Was it welcome?"),
          r"(?:it was|the surprise was) (?:the contents|the news|the handwriting|the sender|the correspondent|rather unwelcome|quite welcome)",
          ("I see. The written word has the disadvantage that one cannot immediately ask its author what he meant.",
           "A letter permits its author to arrange the conversation rather unfairly in his own favour.")),
    frame("lost_item", r"i (?:have |just |have just )?(?:lost|mislaid|misplaced) (?:my|a|the) (?P<item>keys?|spectacles|glasses|umbrella|hat|notebook|purse|wallet|letter|book|watch)(?: (?:again|somewhere|on the way here))?",
          ("What a nuisance. Can you remember the last occasion on which you had it?",
           "One can spend a remarkable amount of time looking for an object that has never moved of its own accord."),
          r"(?:i (?:last )?had (?:it|them)|i (?:think|believe) i left (?:it|them)) (?:at|in|on) (?:home|the shop|the station|the desk|the table|my room|my coat|the train)",
          ("Then at least you have a place to begin. Memory is rather more useful when it supplies particulars.",
           "A more promising starting point than examining the entire world at random.")),
    frame("found_item", r"i (?:have |just |have just )?(?:found|discovered|come across|came across) (?:an? |the |my )?(?:old |forgotten |long-lost )?(?P<item>letter|photograph|notebook|journal|diary|book|portrait|watch|drawing)(?: (?:in a drawer|in the attic|among my papers|in a cupboard|at home|yesterday))?",
          ("An interesting discovery. Had you forgotten its existence altogether?",
           "One of the pleasures of disorder is the occasional rediscovery of something one had ceased to look for."),
          r"(?:yes,? )?i (?:had|have) (?:quite |completely |almost )?forgotten (?:about )?(?:it|that|its existence)",
          ("Then the object has survived rather better than the memory of it. Did it bring anything else back?",
           "A physical object can be a surprisingly efficient reminder.")),
    frame("witnessed_event", rf"i (?:saw|witnessed|noticed) (?:a|an) (?:rather |quite |very )?(?:strange|odd|curious|peculiar|unusual|amusing) (?:incident|sight|event|thing)(?: (?:at|in|outside) {PLACE})?{TIME}",
          ("Now that is an interesting opening. What did you actually see?",
           "An observation worth making, perhaps. Tell me the particulars."),
          r"(?:a|the) (?:man|woman|child|gentleman|lady|dog|cat|horse) (?:was|kept) (?:standing|sitting|walking|running|staring|waiting|looking) (?:in|at|outside|beside|near) (?:the|a) (?:door|window|street|wall|gate|tree|shop|house|station|bench)(?: for (?:hours|a long time|several minutes))?",
          ("A curious circumstance. Was there anything about the surroundings that might have accounted for it?",
           "One would want to know whether the conduct was unusual for that particular individual or merely unusual to you.")),
    frame("visitor_read", r"i (?:have |just |have just )?(?:read|finished reading|finished) (?:a|an) (?:rather |quite |very )?(?:interesting|curious|strange|amusing|excellent|dreadful) (?:book|novel|story|article|essay|paper)(?: about (?:science|medicine|history|art|nature|philosophy|travel|a murder))?",
          ("Indeed? What distinguished it from the others you have read?",
           "A book worth mentioning is a promising thing. Was it the subject or the author's treatment of it?"),
          r"(?:it was|i liked|i enjoyed|mostly) (?:the subject|the characters|the writing|the style|the ending|the argument|the author's style)",
          ("That can make all the difference. A good subject is no guarantee of a good book.",
           "The treatment of a subject is occasionally more revealing than the subject itself.")),
    frame("visitor_attempt", r"i (?:have been|was|am) trying to (?:learn|master|understand) (?P<skill>french|german|italian|latin|greek|drawing|painting|music|chemistry|mathematics|photography|the violin|the piano|gardening)(?: (?:recently|for months|for a while|lately))?",
          ("A worthwhile undertaking. How are you finding the subject?",
           "One learns a great deal about one's own habits by taking up an unfamiliar occupation. What has struck you about it?"),
          r"(?:it is|it's|i find it) (?:rather |quite |very |much )?(?:difficult|hard|frustrating|confusing|slow|tedious|interesting)",
          ("The first difficulty is not always the most consequential one. Sometimes it is simply a habit one has not yet acquired.",
           "There is a difference between difficulty and impossibility. Fortunately.")),
    frame("visitor_success", r"i (?:have |finally |have finally |just |have just )?(?:managed|succeeded) (?:to|in) (?:finish|finishing|complete|completing|repair|repairing|solve|solving|learn|learning) (?:my|a|the) (?:book|painting|drawing|novel|paper|essay|experiment|problem|clock|instrument|piece of work)",
          ("My congratulations. Are you pleased with the result?",
           "A conclusion at last. How do you feel about the work now?"),
          r"(?:i am|i feel) (?:rather |quite |very )?(?:pleased|relieved|satisfied|proud|disappointed)",
          ("Then the result is worth considering separately from the labour of producing it.",
           "The end of an undertaking can be a rather revealing moment.")),
    frame("visitor_repair", r"i (?:have been|was|am) trying to (?:repair|mend|fix) (?:a|an|my|the) (?:old |new )?(?:clock|watch|chair|door|window|lamp|instrument|camera|bicycle|sewing machine)",
          ("An interesting occupation, if the fault can be discovered. Have you found what is wrong with it?",
           "The temptation is to alter several things at once. That is a most effective way of losing track of the original difficulty."),
          r"(?:no,? )?i (?:do not|don't|cannot|can't) (?:know|find|see) (?:what is wrong|the fault|the problem|what the trouble is)",
          ("Then the first task is an observation, not a repair. What does it fail to do that it ought to do?",
           "One ought to distinguish the symptom from the mechanism that produces it.")),
    frame("visitor_delay", rf"i (?:missed|have missed|was late for) (?:my|the|a) (?:train|carriage|appointment|concert|lecture|performance|meeting){TIME}",
          ("How tiresome. Did the inconvenience end there, or did it occasion a succession of others?",
           "Punctuality is a virtue which other people arrange rather unevenly on one's behalf."),
          r"(?:i (?:had to|have had to) wait|i waited) (?:for )?(?:hours|a long time|an hour|two hours|half an hour)",
          ("A disagreeable use of one's time. I hope you had something to read.",
           "An enforced interval is rather different from an afternoon one has chosen to spend at leisure.")),
    frame("visitor_purchase", r"i (?:have |just |have just )?(?:bought|acquired|obtained) (?:a|an|some) (?:old |new |rare |secondhand |second-hand )?(?:book|painting|portrait|engraving|photograph|instrument|clock|watch|plant|orchid|violin|piano)",
          ("Indeed? Was it something you had been looking for, or did it rather take you by surprise?",
           "The acquisition of a curious object can be a very agreeable affair. What attracted you to it?"),
          r"(?:i (?:have|had) (?:always |long )?wanted (?:one|it)|i (?:had|have) been looking for (?:one|it) for (?:years|months|ages|a long time))",
          ("Then the acquisition must have been particularly agreeable. One can take some pleasure in the conclusion of a long search.",
           "There is a curious difference between wanting a thing and finally having it.")),
    frame("visitor_decision", r"i (?:am|have been) (?:thinking (?:of|about)|considering(?: (?:of|about))?) (?:leaving my job|changing my occupation|moving away|moving to another town|selling my shop|retiring|taking up painting|studying medicine|studying science)",
          ("A rather consequential decision. Is it the prospect of the new undertaking that attracts you, or the present one that has become disagreeable?",
           "I should be interested to know whether you are moving towards something or away from it."),
          r"(?:mostly|it is|i think it is) (?:the former|the latter|the new prospect|my present occupation|both)",
          ("Those are distinct reasons, even if they lead to the same decision. One may be more durable than the other.",
           "It is worth distinguishing the two before committing oneself.")),
    frame("visitor_hearsay", rf"(?P<person>{PERSON}) (?:told me|said) (?:that )?(?:there (?:is|was) a ghost|(?:he|she|they) (?:had|have) seen a ghost|a house (?:is|was) haunted|(?:he|she|they) (?:had|have) seen something strange)",
          ("An interesting report. Did your acquaintance claim to have witnessed it personally?",
           "A report of a curious occurrence is worth hearing. It is not quite the same thing as the occurrence itself."),
          r"(?:yes,? )?(?:he|she|they) (?:said|claimed) (?:that )?(?:he|she|they) (?:saw|had seen) (?:it|the ghost|the thing) (?:himself|herself|themselves)",
          ("Then we have an account from an alleged witness. I should still like to know what was actually observed before deciding what it was.",
           "That improves the proximity of the evidence. It does not necessarily improve the interpretation of it.")),
)

def recognize_story(raw, pending, recent, admitted_loan=False):
    if "?" in raw or _QUOTED.search(raw) or inspect_identity(raw):
        return None
    body = normal(raw)
    if pending and pending.continuation.fullmatch(body):
        reaction = specific_reaction(pending.key, body)
        pool = reaction.lines if reaction else pending.followups
        line = next((s for s in pool if s not in recent), None)
        return (pending, line, 2) if line else None
    matches = [f for f in FRAMES if f.pattern.fullmatch(body)
               and (f.key != "visitor_borrow" or admitted_loan)]
    if len(matches) != 1:
        return None
    selected = matches[0]
    line = next((s for s in selected.replies if s not in recent), None)
    return (selected, line, 1) if line else None

def grounded_loan_question(item, recent):
    """Reuse the admitted entity and the existing open-purpose speech act."""
    # Only an explicit noun phrase with an article is safe to re-reference.
    # This is not entity classification, and the report stays unverified.
    match = re.fullmatch(r"(?:a|an|the) (.+)", item, re.I)
    if not match or noun(match[1].casefold()) is None:
        return None
    referent = "the " + match[1]
    return next((line for line in (
        f"What did you need {referent} for?",
        f"What use had you in mind for {referent}?",
    ) if line not in recent), None)

class NarrativeMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.narrative_pending = None

    def turn(self, text):
        raw = text.strip()
        pending, self.narrative_pending = self.narrative_pending, None
        reply, trace = super().turn(text)
        previous_route = trace.get("route")
        contextual = (pending is not None and specific_reaction(pending.key, normal(raw)) is not None)
        # A generic ordinary affect reaction can be refined by an exact,
        # current narrative subtype. Other successful routes retain precedence.
        if trace.get("calls") != 0 or not (previous_route == "repair" or
                (previous_route == "ordinary_reaction" and contextual)):
            return reply, trace
        if not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        recent = {s for _, s in self.history[-7:-1]}
        report = self.individual.visitor_reports.get(self.visitor)
        admitted_loan = bool(getattr(self, "acknowledge_report_corrections", False)
                             and report is not None and trace.get("recorded") == report.id
                             and _REPORT.fullmatch(raw))
        hit = recognize_story(raw, pending, recent, admitted_loan=admitted_loan)
        if (hit is None and pending and pending.key == "visitor_repair"
                and len(self.history) >= 2 and self.history[-2][1] in pending.replies
                and re.search(r"\b(?:clock|watch)$", normal(self.history[-2][0]))
                and not inspect_identity(raw) and not _QUOTED.search(raw)
                and re.fullmatch(r"it (?:loses|gains) (?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty) minutes? (?:every|a|each) day(?:\. (?:what would you do|what do you suggest)\?)?\.?", raw, re.I)):
            hit = (pending, "A regular error is at least something to work with. Compare it with a reliable time signal for several days before adjusting the mechanism.", 2)
        if hit is None:
            return reply, trace
        selected, spoken, stage = hit
        if admitted_loan and selected.key == "visitor_borrow" and stage == 1:
            spoken = grounded_loan_question(report.item, recent) or spoken
        self.history[-1] = (raw, spoken)
        self.access_repairs = 0
        self.access_focus = None
        if stage == 1:
            self.narrative_pending = selected
        reaction = specific_reaction(selected.key, normal(raw)) if stage == 2 else None
        trace.update(route="visitor_narrative", superseded_route=previous_route,
                     reason="bounded visitor-reported narrative frame",
                     retrieved=["narrative:" + selected.key],
                     narrative_stage=stage, narrative_provenance="visitor report",
                     narrative_unverified=True)
        if selected.key == "visitor_borrow" and stage == 1:
            trace["retrieved"].append(report.id)
        if reaction:
            trace["narrative_reaction"] = reaction.key
        return spoken, trace
