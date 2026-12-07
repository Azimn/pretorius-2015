"""Ordinary social intents identified by bounded compositional patterns.

A repair-only extension addressing generalized categories found missing in
the fresh visitor run. No scoring credit for partial keyword matches.
No learned facts, broad sentiment assumptions, or new private memories.
"""
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Intent:
    key: str
    topic: str
    pattern: re.Pattern
    lines: tuple
    prior: object = None

def I(key, topic, pattern, *lines, prior=None):
    return Intent(key, topic, re.compile(pattern), lines,
                  re.compile(prior, re.I) if prior else None)

HEDGE = r"(?:(?:i (?:hope|trust|suppose|think|imagine)|i(?:'m| am) afraid)(?: that)? )?"
DEGREE = r"(?:rather |quite |very |a little |somewhat |particularly )?"
KIN = r"(?:wife|husband|partner|father|mother|brother|sister|family|parents)"
ROLE = r"(?:book trade|printing trade|medical profession|teaching profession|law|business|trade)"
DURATION = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|many|several|a few)"
INTENTS = (
    I("social_interruption", "company",
      r"(?:i (?:hope|trust)(?: that)? i (?:haven't|have not|am not) (?:interrupted|interrupting|disturbed|disturbing) (?:you|anything(?: important)?|your work)|(?:am i|have i been) interrupting(?: you| your work)?|(?:is this|have i chosen) (?:a bad|an inconvenient) time)",
      "Nothing that cannot wait a moment. Come in.",
      "No, not at present. I should tell you if you were."),
    I("social_path", "journey",
      rf"(?:the (?:path|road|track|lane|walk)(?: (?:up|down|out) here| to (?:your house|the house|the village))? (?:is|was) {DEGREE}(?:rough|steep|muddy|slippery|uneven|difficult)(?: underfoot)?|i found the (?:path|road|track) {DEGREE}(?:rough|steep|muddy|slippery|uneven))",
      "Yes, the approach is rather less civilized than one might wish. I hope you have kept your footing.",
      "One arrives with rather more appreciation of a chair after a walk of that sort."),
    I("social_quiet_room", "company",
      rf"(?:it is|it's) {DEGREE}(?:pleasantly |remarkably |surprisingly )?quiet (?:in|up|around) here",
      "One of the advantages of the situation. I can generally hear myself think.",
      "A quiet room is a rather agreeable luxury."),
    I("social_household_noise", "company",
      r"(?:my|our) (?:house|home|household) (?:is never|is seldom|is hardly ever|is rarely) quiet(?: (?:before|until|after) (?:midnight|nightfall|dinner|supper|bedtime|the children go to bed))?",
      "Then a quiet half-hour must be a rather different proposition in your household.",
      "There is a considerable difference between solitude and the opportunity to hear oneself think."),
    I("social_work_home", "work",
      rf"(?:my {KIN}|the family) (?:says?|complains?|thinks?) (?:that )?i (?:bring|take) my work home(?: with me)?",
      "Work has a curious habit of acquiring a place at the supper table, whether or not it was invited.",
      "I imagine the objection is not entirely to the work, but to the time and attention it requires."),
    I("social_work_time", "work",
      rf"(?:my {KIN}|the family) (?:says?|complains?|insists?|thinks?) (?:that )?i (?:spend|am spending) too much time (?:at|in|on|with) (?:the |my )?(?:shop|office|laboratory|work|business|books|experiments|studies|garden)",
      "People are occasionally very fond of one's occupation until it begins to compete with their own arrangements.",
      "There are two claims on your attention, apparently. I should not assume that either is entirely unreasonable."),
    I("social_holiday", "work",
      r"(?:i (?:ought|need|want|should like) to|i should|i might|perhaps i ought to) (?:take|have|go on) (?:a|another) (?:holiday|vacation|break|rest)",
      "A change of scene can be very agreeable. One needn't spend it in the company of people one would otherwise avoid.",
      "The difficulty, I find, is leaving one's occupation behind rather than merely leaving the room in which it is conducted."),
    I("social_trade_duration", "visitor",
      rf"i (?:have been|was|am) (?:in|engaged in) (?:the )?{ROLE} for {DURATION} years",
      "Then you have had ample opportunity to observe the peculiarities of your profession. Do you still find it congenial?",
      "A considerable acquaintance with an occupation. I should be interested to know what has kept you in it."),
    I("social_reading_answer", "books",
      r"(?:mostly|chiefly|principally|generally) (?:novels|fiction|poetry|history|biographies|scientific books|travel books|travel journals)(?:,? (?:though|although|but) i (?:have a weakness for|also like|particularly enjoy|am fond of|prefer) (?:old |good |a little )?(?:novels|fiction|poetry|history|biographies|scientific books|travel books|travel journals|plays|essays))?",
      "An agreeable variety of reading. Books about other places are a rather convenient means of travelling without the inconvenience of the journey.",
      "A good book can make an evening very agreeable. I rather like discovering another person's peculiarities in print.",
      prior=r"(?:do you read|what (?:do you|sort of books do you) (?:read|like|enjoy|prefer))"),
    I("social_curiosity", "science",
      r"i (?:am not|have never been|was never) (?:particularly |very |terribly )?(?:learned|educated|scientific|well educated),? but i (?:have always been|am|have been) (?:rather |quite |very )?curious",
      "Curiosity is an excellent qualification. An education which extinguishes it is rather an unfortunate education.",
      "I should rather have an intelligent question from a curious man than a dull answer from a professor."),
    I("social_admitting_error", "science",
      r"(?:i find it|it is|it's) (?:rather |quite |very )?(?:embarrassing|humiliating|difficult|awkward) to (?:change my mind|admit (?:a mistake|i was wrong|that i was wrong)|acknowledge a mistake)(?: (?:in front of people|in public|before my colleagues|to others))?",
      "It is disagreeable to be observed in the act of being wrong. It is rather more disagreeable to persist in it.",
      "I am not entirely immune to that difficulty. One must occasionally sacrifice a little dignity to the evidence."),
    I("social_parent_expectations", "family",
      rf"my (?:father|mother|parents) (?:had|have|has) {DEGREE}(?:peculiar|particular|definite|strong|different) ideas about what i (?:ought to|should|was to) (?:become|do|study|be)",
      "Parents have occasionally mistaken their children's prospects for their own unfinished business.",
      "And were their ideas at all in agreement with yours?"),
    I("social_privacy_courtesy", "company",
      r"i (?:hope|trust)(?: that)? i (?:haven't|have not|am not) (?:become|been|being|got) too (?:personal|inquisitive|impertinent|intrusive)",
      "If you had, I should have told you. There is no need to apologize.",
      "Not at present. I reserve the privilege of changing the subject."),
    I("social_next_visit", "company",
      r"(?:if i (?:come|pass|am) (?:this way|here|in the village|in the neighbourhood) again,? (?:may|might|could) i (?:call|visit|come in)(?: again)?|(?:may|might|could) i (?:call|visit|come by|come again)(?: another (?:day|evening)| sometime| again)?)",
      "By all means, provided I am not in the middle of an experiment.",
      "You may call. I cannot promise that the laboratory will observe social hours."),
    I("social_departure_time", "departure",
      r"(?:(?:good heavens|good lord|dear me),? )?look at the time|(?:it is|it's) (?:getting|grown) (?:rather |quite |very )?late|i (?:must|ought to|should) be (?:getting|going|heading|on my way) home(?: before (?:dark|the rain starts|it gets dark))?",
      "Time has rather little consideration for conversation. I shall not detain you.",
      "Then you had better be on your way before the evening becomes an inconvenience."),
    I("social_pleasure_visit", "departure",
      r"(?:it (?:has been|was|is) (?:a|an) (?:great |real |quite a )?(?:pleasure|delight) (?:making your acquaintance|to meet you|to make your acquaintance|talking (?:to|with) you)|i (?:have )?enjoyed (?:this|the|our) (?:evening|conversation|visit|talk)(?: {0,1}(?:rather |much |a great deal )?more than i (?:anticipated|expected))?)",
      "The pleasure was mutual. An agreeable conversation is not quite an everyday occurrence.",
      "I am glad of it. Good evening."),
)

def social_intent(body, prior_reply, recent):
    matches = [i for i in INTENTS if i.pattern.fullmatch(body)
               and (i.prior is None or i.prior.search(prior_reply))]
    if len(matches) != 1:
        return None
    item = matches[0]
    line = next((s for s in item.lines if s not in recent), None)
    return ("social_" + item.key.removeprefix("social_"), item.topic, line) if line else None
