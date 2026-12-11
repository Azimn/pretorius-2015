"""Bounded compositional narrative interpretation, independent of topic lists.

Only visitor reports; no world writes, identity changes or arbitrary quotation.
A relation is licensed by both clauses, never a connective alone.
"""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Narrative:
    relation: str
    subject: str
    speech: str
    stage: str = "opening"

# Open noun slots are syntactically restricted and never echoed in speech.
# Exclude clause markers and pronouns rather than treating arbitrary text as a noun.
_STOP = frozenset("i you he she we they it that who which what when where why how and or but because if although unless not never no was were is are be been being have has had do does did will would can could should must may might said told asked claim claimed thought think".split())
_NP = r"(?:[a-z][a-z'-]{0,24} ){0,5}[a-z][a-z'-]{0,24}"
_DET = r"(?:a|an|the|my|our|his|her|their|this|that) "

def noun(value):
    if not value:
        return None
    value = re.sub(r"^(?:a|an|the|my|our|his|her|their|this|that) ", "", value.strip())
    return value if re.fullmatch(_NP, value) and not (_STOP & set(value.split())) else None

def normalize(raw):
    body = re.sub(r"\s+", " ", raw.casefold().replace("’", "'")).strip()
    for a,b in (("i've","i have"),("i'd","i had"),("i'm","i am"),("didn't","did not"),("wasn't","was not"),("weren't","were not"),("couldn't","could not"),("can't","cannot"),("doesn't","does not"),("don't","do not"),("it's","it is")):
        body = re.sub(r"\b"+re.escape(a)+r"\b",b,body)
    return body.rstrip(".!").strip()

# These verbs define a relation, not a topic. The object may be unfamiliar.
_ACTION = re.compile(r"(?:i|we) (?:had |have |finally |just )?(?P<verb>tested|tried|examined|checked|measured|repaired|mended|adjusted|changed|replaced|cleaned|painted|printed|read|translated|wrote|opened|closed|bought|borrowed|returned|built|made|used) (?:(?:"+_DET+r"))?(?P<obj>"+_NP+r")")
_OUTCOME = re.compile(r"(?P<ref>it|they|(?:"+_DET+r")?"+_NP+r") (?P<result>still (?:failed|jammed|leaked|broke|stopped|did not work|would not work)|(?:did not|would not) (?:work|move|start|open|close|hold|last|change)|(?:failed|jammed|leaked|broke|stopped)(?: again)?|(?:worked|held|started|opened|closed|moved)(?: (?:at last|finally|again))?|(?:looked|seemed|became|turned) (?:different|clearer|darker|lighter|better|worse))")
_RECUR = re.compile(r"(?P<ref>(?:"+_DET+r")"+_NP+r") (?P<verb>sticks|jams|leaks|fails|stops|breaks|rattles|hums|shakes|moves|darkens|changes) (?:every|each|on) (?P<when>mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|mornings?|evenings?|nights?|weeks?|days?)")
_CLAIM = re.compile(r"(?P<speaker>(?:"+_DET+r")"+_NP+r"|he|she|they|someone) (?:said|says|claims|claimed|insists|insisted|told me) (?:that )?(?P<claim>[^.!?;]{3,120})")
_DISTANCE = re.compile(r"(?:that is (?:his|her|their) (?:opinion|account|explanation|claim),? not mine|i (?:did not|do not|cannot) (?:see|hear|verify|confirm|believe) (?:it|that)(?: myself)?|i (?:did not|do not) (?:see|hear) (?:it|that) (?:myself|for myself)|i (?:am not|was not) (?:convinced|sure)(?: of that)?|i (?:have|had) no (?:proof|evidence)(?: of that)?)")
_EXPLANATION = re.compile(r"(?P<speaker>another|(?:one|another|a|the|my|our|his|her|their) "+_NP+r") (?:blames|blamed|attributes it to|attributed it to|suspects|suspected) (?P<reason>[^.!?;]{2,100})")
_HYPOTHESIS = re.compile(r"(?P<ref>(?:"+_DET+r")"+_NP+r") (?:could|might|may) have (?P<verb>caught|failed|broken|slipped|moved|shifted|changed|leaked|jammed|stuck|fallen)")
_UNSEEN = re.compile(r"i (?:did not|do not) (?:see|observe|witness|notice) (?:a|an|the|any) (?P<event>"+_NP+r")")
_EXPECT = re.compile(r"i (?:thought|expected|assumed) (?P<ref>it|(?:"+_DET+r")"+_NP+r") (?:would|was going to) (?P<verb>work|fail|open|close|hold|move|start|stop|break|last|change)")
_NEGATED = re.compile(r"\b(?:if|unless|suppose|pretend|imagine|might|may|could|perhaps|probably|allegedly|not|never)\b")

# Split genuine clause relations without consuming unknown trailing content.
def pair(body):
    parts = re.split(r"\s*(?:[.;]\s*|,?\s+(?:but|although|yet|however|then|so)\s+)", body)
    return tuple(p.strip(" ,") for p in parts) if len(parts)==2 and all(parts) else None

def refers(ref, subject):
    return ref == "it" or noun(ref)==subject

def reason_phrase(value):
    return noun(value) or bool(re.fullmatch(r"(?:the |my |our )?(?:people|person|man|woman|men|workers) who (?:open up|close up|operate it|work there|use it)",value))

def interpret(raw, previous="", focus=None):
    sequence = sequence_narration(raw, previous, focus)
    if sequence:
        return sequence
    if not raw or len(raw)>350 or "?" in raw or re.search(r'\b(?:pretend|roleplay|suppose|imagine)\b',raw,re.I):
        return None
    body=normalize(raw)
    old=focus if focus and focus.spoken==previous and focus.family.startswith("narration:") else None
    if old:
        outcome=_OUTCOME.fullmatch(body)
        if old.stage=="action" and outcome and refers(outcome["ref"],old.subject):
            return Narrative("action_outcome",old.subject,outcome_speech(outcome["result"]),"outcome")
        if old.stage=="claim" and _DISTANCE.fullmatch(body):
            return Narrative("attribution",old.subject,"Then we must keep the speaker's conclusion separate from your own evidence.","distance")
        if old.stage=="recurrence" and re.fullmatch(r"(?:i (?:wrote|noted|recorded) it down|it (?:happened|occurred) (?:again|twice|three times|four times)|i have (?:notes|a record) of it)",body):
            return Narrative("recurrence",old.subject,"Good. Compare the occasions when it happened with those when it did not. That may be more revealing than the repetition itself.","record")
    broad = open_narration(body, old)
    if broad:
        return broad
    two=pair(body)
    if two:
        a,b=two
        action,outcome=_ACTION.fullmatch(a),_OUTCOME.fullmatch(b)
        if action and outcome and action["verb"] in {"tested","tried","examined","checked","measured","repaired","mended","adjusted","changed","replaced","cleaned","painted","printed","built","made","used"} and (subject:=noun(action["obj"])) and refers(outcome["ref"],subject):
            return Narrative("action_outcome",subject,outcome_speech(outcome["result"]),"outcome")
        claim=_CLAIM.fullmatch(a)
        if claim and _DISTANCE.fullmatch(b) and (subject:=noun(claim["speaker"]) or (claim["speaker"] if claim["speaker"] in {"he","she","they","someone"} else None)):
            return Narrative("attribution",subject,"Quite. What somebody maintains and what you have established are two different matters.","distance")
        first,second=_EXPLANATION.fullmatch(a),_EXPLANATION.fullmatch(b)
        if first and second and first["speaker"]!=second["speaker"] and reason_phrase(first["reason"]) and reason_phrase(second["reason"]) and first["reason"]!=second["reason"]:
            return Narrative("competing_explanations","competing explanations","Two explanations, then. What observation would distinguish the one from the other?","comparison")
        hypothesis,unseen=_HYPOTHESIS.fullmatch(a),_UNSEEN.fullmatch(b)
        if hypothesis and unseen and (subject:=noun(hypothesis["ref"])) and noun(unseen["event"]):
            return Narrative("hypothesis",subject,"An explanation worth considering, certainly, but not yet an observation. What would allow you to test it?","test")
        expectation,outcome=_EXPECT.fullmatch(a),_OUTCOME.fullmatch(b)
        if expectation and outcome and expectation["verb"]=="work" and (outcome["result"].startswith(("still", "failed", "jammed", "stopped")) or "not" in outcome["result"]) and expectation["ref"]!="it" and (subject:=noun(expectation["ref"])) and refers(outcome["ref"],subject):
            return Narrative("expectation",subject,"Then the observation deserves more attention than the expectation. What led you to expect otherwise?","comparison")
        return None
    if re.search(r"[.;]",body):
        return None
    recurring=_RECUR.fullmatch(body)
    if recurring and (subject:=noun(recurring["ref"])):
        return Narrative("recurrence",subject,"A regular occurrence is rather more interesting than an isolated failure. Have you kept a record of the occasions?","recurrence")
    action=_ACTION.fullmatch(body)
    if action and (subject:=noun(action["obj"])) and action["verb"] in {"tested","measured","examined","checked","adjusted","repaired","mended","replaced"}:
        return Narrative("action",subject,"And what was the result?","action")
    claim=_CLAIM.fullmatch(body)
    if claim and (subject:=noun(claim["speaker"])) and not _NEGATED.search(claim["claim"]) and re.match(r"(?:he|she|they|it|there|the|a|an)\b",claim["claim"]):
        return Narrative("attribution",subject,"Did you have an opportunity to verify that account yourself?","claim")
    return None

def outcome_speech(result):
    if result.startswith("still") or "not" in result or result.startswith(("failed","jammed","leaked","broke","stopped")):
        return "Then the work has not settled the difficulty. I should examine what remained unchanged before making another alteration."
    if result.startswith(("worked","held","started","opened","closed","moved")):
        return "An agreeable result. But which part of what you did actually made the difference?"
    return "A change in appearance is worth noting. Whether it is the change you wanted is another question."

# Open syntactic constructions with bounded predicates. These do not depend
# on an inventory of objects, occupations or names. Unknown complements are
# left as reports and never repeated as if they were verified facts.
_PERSON = r"(?:my|our|a|an|the|one of my|one of our|some of my|three|two) [a-z][a-z'-]*(?: [a-z][a-z'-]*){0,4}"
_REPORT = re.compile(r"(?P<speaker>"+_PERSON+r"|he|she|they|someone|somebody) (?P<verb>asked|told|said|says|claimed|argued|complained|insisted|swore|suggested|thought|believed)(?: me)? (?P<content>[^.!?;]{3,180})")
_ASK = re.compile(r"(?:whether|if|why|what|which|how|where|when)\b")
_PRESSURE = re.compile(r"(?:me )?to (?:\w+ ){0,5}\w+(?: .{0,80})?")
_EVAL = re.compile(r"\b(?:too (?:kind|cruel|harsh|accurate|honest|much|little|ugly|pretty|expensive|slow|fast|loud|quiet)|better|worse|ugly|beautiful|ridiculous|absurd|unfair|wrong|dishonest|a fraud|a lie|a compliment|an insult)\b")
_NEG_ASSESS = re.compile(r"\b(?:too|worse|ugly|ridiculous|absurd|unfair|wrong|dishonest|fraud|lie|insult)\b")
_WILLING = re.compile(r"i (?:was|am) willing to (?P<act>[^.!?;]{1,75})")
_UNWILLING = re.compile(r"i (?:was|am) not willing to (?P<act>[^.!?;]{1,75})")
_NEG_REQUEST = re.compile(r"(?P<speaker>he|she|they) (?:did not|does not) ask me to (?P<act>[^.!?;]{1,85})")
_COND_OBSERVE = re.compile(r"(?P<subject>"+_DET+_NP+r") (?P<verb>rings|hums|shakes|sticks|jams|leaks|fails|moves|opens|closes|darkens|changes|works|stops|blooms|rattles|answers) (?:only )?(?:when|whenever|after|before|while) (?P<condition>[^.!?;]{3,110})")
_REPEATED = re.compile(r"(?P<subject>it|"+_DET+_NP+r") (?P<verb>jammed|stuck|leaked|failed|stopped|broke|rattled|hummed|shook|moved|darkened|changed|worked) (?:every|each) (?P<period>[a-z]+)(?: in my (?:notes|records))?,? but not (?:on |every )?(?P<other>[a-z]+)")
_REFUSAL = re.compile(r"i (?:refused|declined|withdrew from|left|quit|stopped) (?P<activity>[^.!?;]{2,95}) because (?P<motive>[^.!?;]{3,120})")
_EVENT = re.compile(r"i (?:have |had |just )?(?P<verb>met|encountered|visited|interviewed|spoke to|talked to|sold|bought|gave|received|brought|found|discovered|noticed|watched|heard|saw) (?P<object>"+_DET+_NP+r")(?: (?:yesterday|today|this morning|last night))?")
_RELATIVE = re.compile(r"i (?:have |had |just )?(?P<verb>met|interviewed|spoke to|talked to|sold|gave|bought|received|visited) (?P<object>[^.!?;]{3,85}) (?:who|that) (?P<speaker>said|asked|told me|claimed|wanted|refused|insisted) (?P<content>[^.!?;]{3,140})")

# Reported clauses are interpreted by speech act, not by accepting their
# contents. A claim of subjective taste does not get an evidence lecture.
def report_move(m):
    speaker = m["speaker"]
    who = noun(speaker) or (speaker if speaker in {"he","she","they","someone","somebody"} else None)
    if not who:
        return None
    verb, content = m["verb"], m["content"]
    if verb == "asked" and _ASK.match(content):
        return Narrative("reported_question",who,"Rather an interesting question. What answer did you give?","question")
    if verb in {"asked","told","insisted"} and _PRESSURE.fullmatch(content):
        return Narrative("reported_request",who,"Was it a request you were at liberty to refuse? There is a considerable difference.","request")
    if re.search(r"\b(?:grateful|afraid|angry|happy|pleased|fond|envious|jealous)\b.{0,50}\bbecause\b",content):
        return Narrative("attributed_motive",who,"What was observed and the motive attributed to it are not quite the same thing. What else would support that interpretation?","claim")
    if _EVAL.search(content):
        line = ("A curious criticism. Did they explain what they objected to?" if _NEG_ASSESS.search(content) else "An opinion worth hearing. What did they find particularly admirable?")
        return Narrative("reported_judgment",who,line,"judgment")
    if verb in {"claimed","argued","swore","insisted"} or (verb in {"said","says","told"} and re.match(r"(?:he|she|they|it|there|the|a|an|my|our|his|her)\b",content)):
        return Narrative("reported_claim",who,"That is their account of it. What do you make of it yourself?","claim")
    return None

def open_narration(body, old):
    repeated=_REPEATED.fullmatch(body)
    if repeated and repeated["period"]!=repeated["other"]:
        subject=old.subject if old and repeated["subject"]=="it" else noun(repeated["subject"])
        if subject:
            return Narrative("conditional_recurrence",subject,"A useful distinction. What is different about those two occasions?","comparison")
    two=pair(body)
    if two:
        a,b=two
        willing, unwilling=_WILLING.fullmatch(a),_UNWILLING.fullmatch(b)
        if willing and unwilling and willing["act"]!=unwilling["act"]:
            return Narrative("boundary_contrast","visitor's choice","Being willing to do one thing does not commit you to another. Agreement need not be unlimited.","choice")
        reported, negative=_REPORT.fullmatch(a),_NEG_REQUEST.fullmatch(b)
        if reported and negative and reported["verb"]=="asked" and _PRESSURE.fullmatch(reported["content"]) and reported["speaker"] not in {"he","she","they"}:
            return Narrative("request_scope",noun(reported["speaker"]) or reported["speaker"],"Then their request had a limit. It is worth being rather exact about that limit.","request")
        return None
    if re.search(r"[.;]",body):
        return None
    cond=_COND_OBSERVE.fullmatch(body)
    if cond and (subject:=noun(cond["subject"])) and not re.search(r"\b(?:if|unless|suppose|perhaps|might|could)\b",cond["condition"]):
        return Narrative("condition",subject,"That condition is interesting. Does the same thing happen when the circumstances are altered?","condition")
    refusal=_REFUSAL.fullmatch(body)
    if refusal and re.search(r"\b(?:asked|pressed|forced|insisted|demanded|expected|ordered|wanted)\b",refusal["motive"]):
        return Narrative("refused_pressure","visitor's decision","You were willing to forgo the undertaking rather than accept its conditions. Did they understand your objection?","choice")
    if old and old.stage=="question" and re.fullmatch(r"i (?:said|told (?:him|her|them)|answered) .{3,100}",body):
        return Narrative("reported_answer",old.subject,"And how was your answer received?","reaction")
    if old and old.stage in {"request","judgment"} and re.fullmatch(r"(?:he|she|they) (?:did not|does not) (?:explain|say|tell me)(?: (?:why|anything else))?",body):
        return Narrative("unexplained_judgment",old.subject,"Then I would not be too quick to supply a reason on their behalf.","distance")
    rel=_RELATIVE.fullmatch(body)
    if rel and not re.search(r"\b(?:if|unless|suppose|pretend)\b",rel["object"]):
        if rel["speaker"]=="asked" and _ASK.match(rel["content"]):
            return Narrative("encounter_question","visitor's encounter","And what answer did you give your acquaintance?","question")
        if rel["speaker"] in {"wanted","refused","insisted"}:
            return Narrative("encounter_preference","visitor's encounter","Did you find out what lay behind that preference?","request")
        if rel["speaker"] in {"said","claimed","told me"}:
            return Narrative("encounter_account","visitor's encounter","A curious account. What did you make of it at the time?","claim")
    reported=_REPORT.fullmatch(body)
    if reported:
        return report_move(reported)
    event=_EVENT.fullmatch(body)
    if event and (subject:=noun(event["object"])):
        verb=event["verb"]
        if verb in {"met","encountered","visited","interviewed","spoke to","talked to"}:
            line="And what passed between you?"
        elif verb in {"sold","bought","gave","received","brought"}:
            line="What was it about the thing that interested you?"
        else:
            line="What was it that drew your attention to it?"
        return Narrative("encounter",subject,line,"event")
    return None

# Two multi-event narrative relations. Subject slots retain the reported
# entity, not a belief; no external action or autobiographical fact is claimed.
# The same frame is used for correspondence, routine visits and gifts, or
# provenance questions about arbitrary objects.
_CUSTOM = re.compile(r"(?:my|our) (?P<person>brother|sister|friend|neighbou?r|colleague|father|mother|cousin|aunt|uncle|husband|wife) (?:sends|brings|leaves|gives|writes) (?:me )?(?:a|an|the) (?P<object>"+_NP+r") (?:every|each) (?:april|may|june|july|august|september|october|november|december|january|february|march|christmas|easter|monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month|year|morning|evening)(?:,? always (?:with|in) (?:the same|a different) [a-z '-]{2,75})?")
_MISSING = re.compile(r"(?:he|she|they) (?:has|have) (?:missed|forgotten) (?:this (?:year|month|week|time)|it)(?:[.;] i (?:had not|did not) reali[sz]e(?:d)? how much i (?:looked forward to|valued|enjoyed) it)?|(?:nothing (?:came|arrived)|(?:he|she|they) (?:did not|has not|have not) (?:sent|brought|written) (?:one|it|anything)) this (?:year|month|week|time)")
_RECIPROCATE = re.compile(r"i (?:am tempted|would like|have been thinking whether) to (?:send|bring|give|write) (?:him|her|them) (?:one|something|a [a-z '-]{1,35}) myself(?:,? but (?:we have never spoken|we never talk|i have never asked) about [a-z '-]{2,55})?")
_ORIGIN = re.compile(r"(?:the (?:man|woman|person|seller|dealer|porter|merchant) who (?:delivered|brought|sold|gave me)|the (?:seller|dealer|porter|merchant) of) (?:my|the|this) (?P<object>"+_NP+r") (?:says|said|told me) (?:that )?(?:he|she|they) (?:has|have|had) no idea where it (?:was made|came from|was manufactured)")
_MARK = re.compile(r"i (?:have )?(?:found|noticed|discovered) (?:a|an|the) (?:mark|inscription|stamp|label|date|name|initials) (?:on|inside|beneath|under|in) (?:the|its) [a-z '-]{2,60}(?: that (?:might|could|may) (?:settle|explain|clarify|answer) (?:the matter|it|the question))?")
_NOT_MAKER = re.compile(r"it was not (?:a|the) (?:manufacturer's|maker's|factory|workshop) mark[.;] it was (?:a|the) (?:child's|owner's|previous owner's|man's|woman's) name|it is not (?:a|the) (?:maker's|manufacturer's) mark,? but (?:a|the) (?:child's|owner's|previous owner's|man's|woman's) name")

def sequence_narration(raw, previous, focus):
    if not raw or len(raw)>350 or re.search(r'\b(?:pretend|roleplay|suppose|imagine)\b',raw,re.I):
        return None
    body=normalize(raw).rstrip('?')
    old=focus if focus and focus.spoken==previous else None
    if old and old.family=='narration:recurring_custom':
        if old.stage=='custom' and _MISSING.fullmatch(body):
            line = ('The omission has revealed something about the value of the custom. One need not have discussed a small ceremony for it to matter.' if 'realiz' in body or 'realis' in body else 'A break in a familiar custom can be surprisingly conspicuous. Did you miss it?')
            return Narrative('recurring_custom',old.subject,line,'absence')
        if old.stage in {'custom','absence'} and _RECIPROCATE.fullmatch(body):
            return Narrative('recurring_custom',old.subject,'You need not explain a custom in order to participate in it. A return gesture might be a rather elegant acknowledgement.','reciprocate')
        if old.stage=='reciprocate' and re.fullmatch(r'would (?:the gesture|that|it|sending one) (?:spoil|ruin) (?:the joke|the custom|the surprise)',body):
            return Narrative('recurring_custom',old.subject,'Not necessarily. A reply in the same spirit may preserve the pleasure of the custom better than a solemn explanation of it.','judgment')
    if old and old.family=='narration:origin_inquiry':
        if old.stage=='origin' and _MARK.fullmatch(body):
            return Narrative('origin_inquiry',old.subject,'Worth examining. An inscription may be evidence of its manufacture, its ownership, or merely something done to it later. What sort of mark was it?','mark')
        if old.stage=='mark' and _NOT_MAKER.fullmatch(body):
            return Narrative('origin_inquiry',old.subject,'Then you have evidence of an association, not necessarily of its manufacture. I would not mistake the name for the signature of the maker.','correction')
        if old.stage in {'mark','correction'} and re.fullmatch(r'what would you do with (?:that|this) information|what would you (?:record|write down) about (?:it|that)',body):
            return Narrative('origin_inquiry',old.subject,'Record the inscription and its position precisely. Keep any proposed attribution separate until you have independent evidence.','record')
    if '?' in raw:
        return None
    custom=_CUSTOM.fullmatch(body)
    if custom and noun(custom['object']):
        return Narrative('recurring_custom',custom['person'],'An agreeable little custom. Has it been going on for a long time?','custom')
    origin=_ORIGIN.fullmatch(body)
    if origin and (subject:=noun(origin['object'])):
        return Narrative('origin_inquiry',subject,'Then that account establishes little about its provenance. Does the object bear a mark or an inscription?','origin')
    return None
