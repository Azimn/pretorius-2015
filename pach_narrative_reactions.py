"""Meaning-specific reactions inside established visitor narrative frames.

Finite, mutually exclusive subtypes distinguish what a visitor actually
reports. No general sentiment inference, and no extrapolation to facts.
"""
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Reaction:
    key: str
    frame: str
    pattern: re.Pattern
    lines: tuple

def R(key, frame, pattern, *lines):
    return Reaction(key, frame, re.compile(pattern), lines)

ATTEMPT = r"(?:it is|it's|i find it) (?:rather |quite |very |much )?"
SUCCESS = r"(?:i am|i feel) (?:rather |quite |very )?"
DISPUTE = r"(?:it was|i think it was|mostly) "
LETTER = r"(?:it was|the surprise was) "
READ = r"(?:it was|i liked|i enjoyed|mostly) "
DECISION = r"(?:mostly|it is|i think it is) "

# Purpose of a reported loan, licensed only by the current narrative frame.
# Reject compounds and modal/negative qualifiers rather than infer intention.
LOAN_PURPOSE_PREFIX = r"(?:i (?:needed|wanted) it )?to "
_LOAN_COMPLEMENT = r"(?: (?!and\b|or\b|but\b|not\b|never\b|perhaps\b|if\b|unless\b|might\b|could\b|would\b|should\b|instead\b)[a-z]+){0,8}"
LOAN_READ = LOAN_PURPOSE_PREFIX + r"(?:read|study|consult)" + _LOAN_COMPLEMENT
LOAN_EXAMINE = LOAN_PURPOSE_PREFIX + r"(?:examine|compare|inspect|measure|observe)" + _LOAN_COMPLEMENT
LOAN_REPAIR = LOAN_PURPOSE_PREFIX + r"(?:repair|mend|fix)" + _LOAN_COMPLEMENT
LOAN_PURPOSE = r"(?:" + "|".join((LOAN_READ, LOAN_EXAMINE, LOAN_REPAIR)) + r")"

REACTIONS = (
    R("loan_reading", "visitor_borrow", LOAN_READ,
      "I hope you find something worth knowing in it. One cannot always tell beforehand.",
      "An agreeable use of a loan, if it repays your attention."),
    R("loan_examination", "visitor_borrow", LOAN_EXAMINE,
      "Now that interests me. I should like to hear what you discover.",
      "The result is the interesting part. Having the apparatus is only the beginning."),
    R("loan_repair", "visitor_borrow", LOAN_REPAIR,
      "I hope the instrument is less troublesome than the thing you mean to mend.",
      "A practical undertaking. I hope it saves you more labour than it costs."),
    R("learning_interest", "visitor_attempt", ATTEMPT + r"interesting",
      "Good. An unfamiliar subject is particularly agreeable when it begins to disclose questions one hadn't thought to ask.",
      "That is a rather better inducement to continue than mere obligation."),
    R("learning_difficulty", "visitor_attempt", ATTEMPT + r"(?:difficult|hard)",
      "The first difficulty is not always the most consequential one. Sometimes it is simply a habit one has not yet acquired.",
      "There is a difference between difficulty and impossibility. Fortunately."),
    R("learning_frustration", "visitor_attempt", ATTEMPT + r"frustrating",
      "A tiresome state of affairs. I find it useful to distinguish the difficulty itself from one's annoyance at encountering it.",
      "An undertaking may be worth pursuing without being agreeable at every moment."),
    R("learning_confusion", "visitor_attempt", ATTEMPT + r"confusing",
      "Then I should be inclined to discover precisely where the subject ceases to make sense. One obscure point can spoil a great many perfectly clear ones.",
      "It is rather easier to examine a particular perplexity than an entire perplexing subject."),
    R("learning_slow", "visitor_attempt", ATTEMPT + r"slow",
      "The rate of one's progress is not always an indication of the quality of it.",
      "There are things one can learn quickly and understand very badly."),
    R("learning_tedium", "visitor_attempt", ATTEMPT + r"tedious",
      "What a pity. There may be something worth discovering beneath the tedious preliminaries.",
      "Tedium is not a particularly reliable measure of the value of an undertaking."),
    R("achievement_pleasure", "visitor_success", SUCCESS + r"(?:pleased|satisfied)",
      "An agreeable result, then. It is pleasant when the thing itself repays the labour.",
      "Good. Finishing something and being satisfied with it are two distinct accomplishments."),
    R("achievement_relief", "visitor_success", SUCCESS + r"relieved",
      "Then you may enjoy the luxury of not having to attend to it for a while.",
      "Relief is a very considerable pleasure after a troublesome undertaking."),
    R("achievement_pride", "visitor_success", SUCCESS + r"proud",
      "Quite properly, if it represents an accomplishment you value. There is no virtue in pretending otherwise.",
      "One may take pleasure in one's own work without requiring an audience to applaud it."),
    R("achievement_disappointment", "visitor_success", SUCCESS + r"disappointed",
      "A disagreeable conclusion after so much effort. Finishing a thing does not oblige one to be satisfied with it.",
      "Then perhaps it has taught you something about what you had hoped to accomplish."),
    R("dispute_manner", "dispute", DISPUTE + r"(?:the manner|the way (?:he|she|they) spoke|the tone)",
      "There is a considerable difference between disputing a proposition and taking offence at the person who advances it.",
      "A disagreeable manner can make a perfectly reasonable objection almost impossible to hear."),
    R("dispute_subject", "dispute", DISPUTE + r"the subject",
      "Then there may be a genuine difference of opinion, rather than merely a quarrel about manners.",
      "A disagreement about the substance of a matter is worth distinguishing from a personal affront."),
    R("dispute_misunderstanding", "dispute", DISPUTE + r"a misunderstanding",
      "A misunderstanding is occasionally rather harder to resolve than a genuine difference of opinion.",
      "One can spend an extraordinary amount of time defending a position that neither party actually holds."),
    R("letter_contents", "unexpected_letter", LETTER + r"(?:the contents|the news)",
      "I see. The written word has the disadvantage that one cannot immediately ask its author what he meant.",
      "News in a letter has the peculiar property of arriving without the person best placed to explain it."),
    R("letter_sender", "unexpected_letter", LETTER + r"(?:the sender|the correspondent)",
      "An unexpected correspondent is quite a different surprise from unexpected news.",
      "One may be considerably more interested in why a person has written than in what the letter contains."),
    R("letter_handwriting", "unexpected_letter", LETTER + r"the handwriting",
      "Handwriting can be an unexpectedly familiar thing. One sometimes recognizes the hand before attending to the words.",
      "There is a great deal of individuality in the manner of putting a sentence on paper."),
    R("letter_welcome", "unexpected_letter", LETTER + r"quite welcome",
      "An agreeable surprise, then. Those are somewhat less plentiful than disagreeable ones.",
      "I am glad it was welcome. An unexpected letter need not be an intrusion."),
    R("letter_unwelcome", "unexpected_letter", LETTER + r"rather unwelcome",
      "How disagreeable. The post has no consideration whatsoever for one's arrangements.",
      "An unwelcome letter can demand attention rather out of proportion to the paper it occupies."),
    R("reading_subject", "visitor_read", READ + r"the subject",
      "A good subject is a considerable advantage, though I have known authors to do their utmost to squander it.",
      "One sometimes reads a very indifferent book for the sake of a very interesting subject."),
    R("reading_characters", "visitor_read", READ + r"the characters",
      "That is a considerable accomplishment in a novelist. People who seem to have affairs of their own are rather more interesting than obedient illustrations.",
      "I enjoy characters who occasionally surprise even the reader who knows them well."),
    R("reading_style", "visitor_read", READ + r"(?:the writing|the style|the author's style)",
      "The manner of saying a thing is occasionally more revealing than the thing said.",
      "A writer with a recognizable voice can make an otherwise ordinary subject quite agreeable."),
    R("reading_ending", "visitor_read", READ + r"the ending",
      "An ending can alter one's opinion of everything that preceded it. Not invariably for the better.",
      "The conclusion is an exceedingly inconvenient place for an author to lose his judgment."),
    R("reading_argument", "visitor_read", READ + r"the argument",
      "An interesting argument can be worth reading even when one does not accept its conclusion.",
      "A well-arranged argument is a pleasure, provided the arrangement has not been achieved at the expense of the evidence."),
    R("decision_attraction", "visitor_decision", DECISION + r"(?:the former|the new prospect)",
      "Then there is something particular drawing you towards the change. That is rather more informative than a general dissatisfaction.",
      "An attractive prospect deserves examination on its own merits."),
    R("decision_escape", "visitor_decision", DECISION + r"(?:the latter|my present occupation)",
      "Then the present arrangement is the difficulty. Leaving it and finding a satisfactory replacement are not necessarily the same undertaking.",
      "It is worth distinguishing what one wishes to escape from what one hopes to find."),
    R("decision_both", "visitor_decision", DECISION + r"both",
      "Then there are two reasons for the same decision. It may be worth considering them separately.",
      "The attractions of a new occupation and the deficiencies of the old one need not be measured on the same scale."),
)

def specific_reaction(frame, body):
    hits = [r for r in REACTIONS if r.frame == frame and r.pattern.fullmatch(body)]
    return hits[0] if len(hits) == 1 else None
