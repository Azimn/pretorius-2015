"""Bounded subject/predicate/complement recognition within a delivered criterion.
An identified proposition is reported testimony, not a verified event.
"""
import re
from types import MappingProxyType
from pach_counterexample import CounterexampleVisit, counterexample
from pach_missed_answer import single_statement
from pach_observation import clean

CLAIM_STRUCTURE="hybrid-integrated-claim-structure-offline"

# A small compositional grammar. Terms are not globally interchangeable:
# an assistant's finding is not necessarily a crack, and identical readings
# without independent observation are not corroboration.
ROLES=MappingProxyType({
 "patron":r"(?:the (?:sponsor|financier|patron|benefactor|man paying for it|gentleman funding it))",
 "trial":r"the (?:second|repeated|repeat|subsequent) (?:trial|experiment|test)",
 "assistant":r"the (?:apprentice|assistant|pupil|boy)",
 "observer":r"(?:an independent (?:observer|witness)|a second independent (?:observer|witness)|someone quite independent)",
 "secondary":r"(?:another|a second) (?:observer|witness|investigator)",
 "instrument":r"(?:the (?:instrument|apparatus|equipment)|we)",
})
EVENTS=MappingProxyType({
 "observe":r"(?:observed|saw|noticed)",
 "observe_inf":r"(?:observe|see|notice)",
 "yield":r"(?:gave|produced|yielded|returned)",
 "detect":r"(?:detected|discovered|found|noticed|spotted)",
 "record":r"(?:recorded|obtained|got|measured)",
 "decline":r"(?:turned down the (?:offer|invitation)|declined the (?:offer|invitation)|refused(?: the (?:offer|invitation))?|said no)",
 "carry":r"(?:arrived|reached|was carried to)",
})
OBJECTS=MappingProxyType({
 "observed":r"(?:the (?:discovery|phenomenon|event)|it)",
 "reverse":r"(?:an? |the )(?:contrary|opposite|reverse) (?:reading|result|outcome)",
 "defect":r"a (?:defect|fault|flaw|crack) in the (?:apparatus|vessel|instrument|equipment)",
 "same":r"(?:the same|identical|matching) (?:numbers|readings|figures|results)",
 "lodging":r"(?:kept|retained|remained in) (?:his|the) (?:rooms|lodging|lodgings|quarters)",
 "upper":r"(?:upstairs|the (?:top|summit)|the upper room)",
 "intact":r"(?:intact|undamaged|without damage|safe and sound)",
})
R,E,O=ROLES,EVENTS,OBJECTS
# Only anchored assertions in a known, preceding topical affordance.
GRAMMAR=MappingProxyType({
 "discovery named for its sponsor":(
  (rf"{R['patron']} (?:personally )?{E['observe']} {O['observed']} (?:first|himself)",
   rf"{R['patron']} was the first to {E['observe_inf']} {O['observed']}"),
  "If the man who paid for it was also the observer, that changes the question considerably. I should still like to see his account."),
 "perfectly obedient experiment":(
  (rf"{R['trial']} {E['yield']} {O['reverse']}",),
  "A contrary result is worth more than a comfortable repetition, provided the circumstances were comparable. What was altered?"),
 "apprentice who talks back":(
  (rf"{R['assistant']} {E['detect']} {O['defect']}",),
  "Then the objection has a decidedly practical use. Let us establish whether the defect is real before we dispense with the apprentice."),
 "discoveries made by amateurs":(
  (rf"{R['observer']} {E['record']} {O['same']}",
   rf"{R['secondary']} independently {E['record']} {O['same']}"),
  "Independent agreement would be useful. I should like to compare their methods as well as their figures."),
 "genteel coercion":(
  (rf"he {E['decline']} and {O['lodging']}",r"he said no and nobody turned him out"),
  "If his refusal cost him nothing in the way of lodging, the invitation may indeed have been voluntary. That is the distinction."),
 "tall tower as a place to work":(
  (rf"the (?:apparatus|instrument|equipment) {E['carry']} {O['upper']} {O['intact']}",
   rf"we (?:got|carried|brought) the (?:apparatus|instrument|equipment) {O['upper']} {O['intact']}"),
  "If it came through the ascent uninjured, one objection to the tower is answered. I shall reserve judgment on the staircase itself."),
})
COMPILED={k:(tuple(re.compile(r"(?:but |in fact )?"+p,re.I) for p in patterns),line)
          for k,(patterns,line) in GRAMMAR.items()}

def structured_claim(raw,topic):
    entry=COMPILED.get(topic)
    if entry is None or not single_statement(raw) or len(raw)>240:return None
    # Interior punctuation, quotation, uncertainty and negation are not
    # stripped. All slots must compose into the entire affirmative claim.
    body=clean(raw)
    return entry[1] if any(p.fullmatch(body) for p in entry[0]) else None

class ClaimStructureVisit(CounterexampleVisit):
    def _counter_line(self,raw,topic):
        return super()._counter_line(raw,topic) or structured_claim(raw,topic)

    def turn(self,text):
        reply,trace=super().turn(text)
        topic=trace.get("topic")
        if (trace.get("route")=="counterexample" and counterexample(text,topic) is None
                and structured_claim(text,topic)==reply):
            trace.update(route="structured_claim",retrieved=[trace["retrieved"][0]+":structure"])
        return reply,trace
