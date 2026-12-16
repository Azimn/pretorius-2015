"""A visit-local evidence rejoinder, added to the offline social experiment.

A reported result is not a world fact. Preserve the speaker, separate a second
trial from a second result, and do not erase a neighboring report on correction.
Original dialogue; behavioral sources: PARRY topical continuation, Wilcox
responders/rejoinders, and the project's earlier standalone evidence branch.
"""
from dataclasses import dataclass, replace
import re
from time import perf_counter

from pach_habits import HabitVisit, clauses, recognize

OBSERVATION = "hybrid-integrated-observation-offline"

_EVENTS = {
    "move": ("moved", "move", "moves", "shifted", "shift", "shifts"),
    "click": ("clicked", "click", "clicks"),
    "ring": ("rang", "ring", "rings"),
    "appear": ("appeared", "appear", "appears"),
    "darken": ("darkened", "darken", "darkens", "looked dark"),
    "clear": ("cleared", "clear", "clears", "looked clear"),
    "curl": ("curled", "curl", "curls"),
    "flatten": ("lay flat", "lies flat", "lie flat", "flattened", "flatten", "flattens"),
    "slip": ("slipped", "slip", "slips", "failed", "fail", "fails"),
    "hold": ("held", "holds", "hold", "closed", "close", "closes", "stayed shut"),
    "stop": ("stopped", "stop", "stops"),
    "turn": ("turned", "turn", "turns", "spun", "spin", "spins"),
    "work": ("worked", "work", "works", "worked perfectly", "works perfectly",
             "ran normally", "runs normally", "worked properly", "works properly"),
    "rise": ("rose", "rise", "rises", "lifted", "lift", "lifts"),
    "sink": ("sank", "sink", "sinks", "dropped", "drop", "drops"),
    "change": ("changed", "change", "changes"),
}
_EVENT_BY_TOKEN = {term: key for key, terms in _EVENTS.items() for term in terms}
_PAST = dict(move="moved", shift="shifted", click="clicked", ring="rang", appear="appeared",
             darken="darkened", clear="cleared", curl="curled", **{"lie flat":"lay flat"},
             flatten="flattened", slip="slipped", fail="failed", hold="held", close="closed",
             stop="stopped", turn="turned", spin="spun", rise="rose", lift="lifted", sink="sank",
             drop="dropped", change="changed", work="worked")
_EVENT = "|".join(re.escape(term) for term in sorted(_EVENT_BY_TOKEN,key=len,reverse=True))
_OBJECTS = (
    r"needle|pointer|hand|lever|clock|pendulum|spring|hinge|clasp|latch|lock|wheel|"
    r"bell|disc|disk|plate|pane|glass|lens|strip|sheet|paper|stain|spot|column|"
    r"float|rod|tube|cylinder|coin|figure|mark|specimen|sample|scale|vane|shutter|cord|"
    r"ring|washer|magnet|reading|foil|thread|mirror|vial|dye|ink"
)
_OBJECT = rf"(?:[a-z][a-z-]* ){{0,2}}(?:{_OBJECTS})"
_SUBJECT = rf"(?:(?:the|my|this|that) (?P<object>{_OBJECT})|(?P<pronoun>it))"
_EVENT_PHRASE = (
    rf"(?P<negative>never |did not |didn't |does not |doesn't )?"
    rf"(?P<verb>{_EVENT})"
    r"(?: (?P<condition>(?:only |even )?(?:when|while|if|under|with|without|on|at|upon|"
    r"after|in|beneath|as soon as|whenever|until) [a-z][a-z ,'-]{1,67}))?"
)
_REPORT = re.compile(
    rf"(?:(?P<retract>no|rather|actually|i was mistaken)[,.]? )?"
    rf"(?:i (?:saw|observed|noticed|found) (?:that )?)?{_SUBJECT} {_EVENT_PHRASE}",re.I)
_WITNESS_INFINITIVE = re.compile(rf"i (?:saw|observed|watched) {_SUBJECT} {_EVENT_PHRASE}",re.I)
_FRONTED = re.compile(
    rf"(?P<condition>(?:on|under|without|with|beneath|in|at) (?:the|a|an|my|this) "
    rf"[a-z][a-z -]{{1,38}}?),? (?P<subject>it|(?:the|my|this|that) {_OBJECT}) "
    rf"(?P<verb>(?:{_EVENT}))", re.I)
_CAUSE_CHOICE = re.compile(
    r"(?:i (?:cannot|can't) tell|i (?:do not|don't) know|i wonder) whether (?:it is )?"
    r"(?P<a>the [a-z][a-z -]{1,24}) or (?P<b>the [a-z][a-z -]{1,24})"
    r"(?: (?:is at fault|is responsible|caused it))?",re.I)
_CONTRAST = re.compile(
    rf"\s*,?\s+(?:but|whereas|while)\s+(?=(?:it|(?:the|my|this|that) {_OBJECT}) "
    rf"(?:never |did not |didn't )?(?:{_EVENT})\b)",re.I)
_COORD = re.compile(rf",? +(?:and|but|whereas) +(?=(?:{_EVENT})\b)", re.I)
_INTRODUCE = re.compile(
    rf"(?:but )?(?:the|my|this) (?P<object>{_OBJECT}) is (?:what puzzles me|what concerns me|"
    r"what I can't account for|the part I can't explain)", re.I)
_BOUNDARY = re.compile(
    r"^(?:never mind\b|(?:let us|let's) (?:leave|drop|change)\b|"
    r"(?:i (?:would|should) rather not|please do not ask|kindly don't ask)\b)",re.I)
_UNSAFE = re.compile(
    r"\b(?:said|says|told|heard|swears?|claims?|reports?|seems?|apparently|"
    r"perhaps|possibly|might|would|could|suppose|imagine|because|unless|or)\b|"
    r"^\s*(?:if|had|were)\b", re.I)
_QUOTED = re.compile(r'["“”‘]|(?<!\w)\'|(?<=\w)\'(?=$|\s|[,.!?])')
_COUNT = r"(?:once|twice|thrice|(?:two|three|four|five|six|seven|eight|nine|ten|[1-9][0-9]?) times)"
_RETRY = re.compile(
    rf"(?P<action>i (?:(?:tried|tested|did|repeated|ran) (?:it|the (?:test|trial|experiment))|"
    rf"(?:tried|tested) (?:the|my|this) (?P<object>{_OBJECT})|did))"
    rf"(?P<count> {_COUNT})?(?P<again> again)?"
    r"(?:,? (?:and )?with (?P<change>(?:another|a (?:new|fresh|different)|the same(?! result\b)) [a-z][a-z -]{0,30}))?"
    r"(?:,? (?P<same>with the same result|and (?:got|had|saw) the same result))?",re.I)
_RETRY_DETAILS = re.compile(
    rf"(?P<count>{_COUNT})(?:,? (?:and )?with "
    r"(?P<change>(?:another|a (?:new|fresh|different)|the same(?! result\b)) [a-z][a-z -]{0,30}))?"
    r"(?:,? (?P<same>with the same result|and (?:got|had|saw) the same result))?",re.I)
_SAME = re.compile(
    rf"(?:same result|the same thing happened(?: every time| again)?|it did the same(?: thing)?(?: again)?|"
    rf"it (?:{_EVENT}) (?:again|every time))", re.I)
_CHANCE = re.compile(
    r"(?:do you (?:still )?think (?:it|that) was (?:chance|bad luck)|"
    r"(?:do )?you still think i merely had bad luck|"
    r"does (?:it|that) (?:prove|settle) (?:it|anything)|is it (?:still )?just chance)", re.I)
_NEXT = re.compile(r"(?:what (?:would|will|should) you (?:do|try|look at)(?: next| now)?|"
                   r"what next|and now|what does that leave us)",re.I)
_RECALL = re.compile(rf"(?:and|what about) (?:the|my|this) (?P<object>{_OBJECT})",re.I)
_ONE = re.compile(r"(?:why (?:do|would) you mistrust|(?:why|what makes you) doubt) (?:an? )?"
                  r"(?:single observation|observation (?:made|taken) only once)",re.I)

@dataclass(frozen=True)
class Report:
    subject: str
    event: str
    token: str
    positive: bool
    condition: str | None

@dataclass(frozen=True)
class Thread:
    reports: tuple[Report, ...] = ()
    pending: str | None = None
    trials: str | None = None
    same: bool | None = None
    variation: str | None = None
    target: str | None = None
    ttl: int = 2

def clean(text):
    return text.strip().rstrip(" .?!,")

def direct_report(text):
    # Keep a quoted or second-hand statement separate from visitor observation.
    if text.rstrip().endswith("?") or _QUOTED.search(text) or _UNSAFE.search(text):
        return None
    body = clean(text)
    front = _FRONTED.fullmatch(body)
    if front:
        body = f"{front['subject']} {front['verb']} {front['condition']}"
    a = _REPORT.fullmatch(body) or _WITNESS_INFINITIVE.fullmatch(body)
    if not a or (a["condition"] and re.match(r"(?:only |even )?(?:if|until)\b",a["condition"],re.I)):
        return None
    return a

def fields(match, subject):
    event = match["verb"].casefold()
    return Report(subject, _EVENT_BY_TOKEN[event], _PAST.get(event,event), not match["negative"],
                  match["condition"].lower() if match["condition"] else None)

def article(subject):
    return "the " + subject

def speak_condition(condition):
    return re.sub(r"\bi\b","you",condition,flags=re.I)

def reply_recall(r):
    if not r.positive:
        return f"Your account now is that {article(r.subject)} did not {('lie flat' if r.event=='flatten' else _EVENTS[r.event][1])}."
    if r.condition:
        return f"You said {article(r.subject)} {r.token} {speak_condition(r.condition)}."
    return f"You said {article(r.subject)} {r.token}."

class ObservationVisit(HabitVisit):
    def __init__(self, individual, visitor):
        super().__init__(individual, visitor)
        self.observations = None

    def _observation_reply(self, raw, line, thread, used, pieces, key, start, companion=None):
        self.observations = thread
        # Retain an explicitly acknowledged hospitality offer if one was made.
        self.habit = companion.topic if companion else None
        self.ordinary_topic = None
        self._last_gambit = None
        self._used_followups.clear()
        reply, trace = self._emit(raw, line, companion.d if companion else None, key, start)
        trace.update(route="observation", retrieved=["evidence:"+key],
                     covered=sorted(used), unhandled=sorted(set(range(len(pieces)))-used),
                     evidence=[dict(subject=x.subject, event=x.event, positive=x.positive, condition=x.condition,
                                    source="visitor_report") for x in (thread.reports if thread else ())],
                     trial_count=thread.trials if thread else None, repeated_result=thread.same if thread else None,
                     pending_evidence=thread.pending if thread else None,
                     variation=thread.variation if thread else None,
                     repeat_subject=thread.target if thread else None)
        return reply, trace

    def _recognition_text(self, raw):
        return raw

    def turn(self, text):
        raw = text.strip()
        if not raw or len(raw)>1200:
            raise ValueError("visitor turn must be 1 to 1200 characters")
        start = perf_counter()
        pieces = clauses(self._recognition_text(raw))
        thread, self.observations = self.observations, None
        if any(_BOUNDARY.search(p) or (recognize(p,None) and recognize(p,None).key in
               {"release","privacy","parting"}) for p in pieces if not _QUOTED.search(p)):
            return super().turn(raw)
        # Don't steal full-turn comforts from the parent on unrelated input.
        working = thread or Thread()
        used, fresh, revisions = set(), [], []
        first_source = None
        ambiguous = False
        explicit_subject = None
        introduction = None
        for i,p in enumerate(pieces):
            named_intro = _INTRODUCE.fullmatch(clean(p)) if not _QUOTED.search(p) else None
            if named_intro:
                explicit_subject, introduction = named_intro["object"].lower(), i
                continue
            segments = _CONTRAST.split(p)
            if len(segments)==1:
                coordinated = _COORD.split(p)
                if len(coordinated)==2:
                    segments = [coordinated[0], "it "+coordinated[1]]
            inferred = explicit_subject
            staged = []
            local_revisions = []
            for j,s in enumerate(segments):
                match=direct_report(s)
                if not match:
                    break
                named = match["object"]
                subjects = {r.subject for r in (*working.reports,*fresh,*staged)}
                subject = named.lower() if named else (inferred or (next(iter(subjects)) if len(subjects)==1 else None))
                if not subject:
                    if thread and len(subjects)>1:
                        ambiguous=True
                        used.add(i)
                    break
                r = fields(match,subject)
                previous = [x for x in (*working.reports,*fresh) if x.subject==subject and x.event==r.event]
                if len(segments)==1 and previous and (match["retract"] or not r.positive):
                    opposite = [x for x in previous if x.positive != r.positive and
                                (not r.condition or x.condition==r.condition)]
                    if len(opposite)>1 and not r.condition:
                        ambiguous=True
                        used.add(i)
                        break
                    if opposite:
                        local_revisions.append((opposite[0],r))
                    else:
                        # This is a new report with an old grammatical form, not a proven retraction.
                        staged.append(r)
                elif match["retract"]:
                    possibilities = [x for x in (*working.reports,*fresh) if x.subject==subject
                                     and (not r.condition or x.condition==r.condition)]
                    if len(segments)==1 and len(possibilities)==1:
                        local_revisions.append((possibilities[0],r))
                    else:
                        if possibilities:
                            ambiguous=True
                            used.add(i)
                        break
                else:
                    staged.append(r)
                inferred=subject
            else:
                first_source = i if first_source is None else first_source
                fresh.extend(staged)
                revisions.extend(local_revisions)
                used.add(i)
                if introduction is not None and any(r.subject==explicit_subject for r in staged):
                    used.add(introduction)
            explicit_subject, introduction = None, None
        if revisions:
            # Multiple revisions in one turn retain their individual report targets.
            for old,new in revisions:
                fresh = [x for x in fresh if x != old]
                working=replace(working,reports=tuple(x for x in working.reports if x!=old))
                fresh.append(replace(new,condition=new.condition or old.condition))
        if fresh:
            # Open new comparisons instead of accumulating unrelated specimens forever.
            all_reports=tuple(dict.fromkeys((*working.reports,*fresh)))[-4:]
            working=replace(working,reports=all_reports,trials=None,same=None,variation=None,target=None)
        # Read explicit repetitions only against a live owned evidence thread, or after
        # a repeat has actually been requested in public. Don't infer the result.
        repeated=False
        repeat_questions=[]
        for i,p in enumerate(pieces):
            if i in used or _QUOTED.search(p) or _UNSAFE.search(p):
                continue
            body=clean(p)
            if _ONE.fullmatch(body) and p.endswith("?"):
                repeat_questions.append(i)
                continue
            if not (thread and (thread.reports or thread.pending)):
                continue
            a=_RETRY.fullmatch(body) if not p.endswith("?") else None
            if a and (a["count"] or a["again"] or a["same"] or working.pending=="repeat"):
                if body.casefold()=="i did" and working.pending!="repeat":
                    continue
                subjects = {r.subject for r in thread.reports}
                if a["object"] and a["object"].casefold() not in subjects:
                    continue
                target = (a["object"].casefold() if a["object"] else
                          next(iter(subjects)) if len(subjects)==1 else None)
                if len(subjects)>1 and not target:
                    ambiguous=True
                    used.add(i)
                    continue
                change = a["change"]
                if i+1<len(pieces) and not pieces[i+1].endswith("?") and not _UNSAFE.search(pieces[i+1]):
                    detail=_RETRY_DETAILS.fullmatch(clean(pieces[i+1]))
                else:
                    detail=None
                if detail and not a["count"]:
                    a=detail
                    change=a["change"] or change
                    used.add(i+1)
                # Mentioning a different part does not establish a different specimen.
                same = bool(a["same"])
                if change and change.lower().endswith(" with the same result"):
                    change = change[: -len(" with the same result")]
                    same = True
                working=replace(working,trials=a["count"].strip() if a["count"] else None,
                                same=True if same else None,variation=change,target=target,pending="result",ttl=2)
                used.add(i)
                repeated=True
            elif thread.pending=="result" and not p.endswith("?") and _SAME.fullmatch(body):
                if not working.target and len({r.subject for r in working.reports})>1:
                    ambiguous=True
                    used.add(i)
                    continue
                event_match=re.match(rf"it (?P<verb>{_EVENT}) ",body,re.I)
                if event_match and not any(r.event==_EVENT_BY_TOKEN[event_match["verb"].casefold()]
                                           for r in working.reports if not working.target or r.subject==working.target):
                    # New outcome without a binding; do not silently interpret as confirmation.
                    continue
                working=replace(working,same=True,pending=None)
                used.add(i)
                repeated=True
        # Questions are resolved only using the presently attributed thread.
        reply = key = None
        if ambiguous:
            reply,key="Which observation do you mean? I don't want to cross the two accounts.","clarify_reference"
        elif revisions:
            subjects=list(dict.fromkeys(new.subject for _,new in revisions))
            if len(subjects)==1:
                suffix=" The other observation stands as reported." if len({x.subject for x in working.reports})>1 else ""
                reply,key=f"Then we must amend the account of {article(subjects[0])}."+suffix,"named_revision"
            else:
                reply,key="Then both entries must be amended. Let us not explain the mistakes as though they were observations.","named_revision"
            working=replace(working,pending=None,trials=None,same=None,variation=None,target=None)
        elif repeated:
            if working.same:
                reply,key="The same result on repeating it is worth taking seriously. It doesn't tell us why it happened.","reported_repeat"
                working=replace(working,pending=None)
            else:
                lead = ("So you changed something between trials. " if working.variation and
                        not working.variation.casefold().startswith("the same ") else "Then you have repeated the trial. ")
                reply,key=lead+"Did it give the same result? That's the point I'd want settled.","repeat_without_result"
        elif fresh:
            pair = next(((a,b) for a in fresh for b in fresh if
                         a.subject==b.subject and a.condition and b.condition and a.condition!=b.condition),None)
            if pair:
                a,b=pair
                # The wording makes no assumption that the second condition alone caused the change.
                if a.event==b.event and a.positive==b.positive:
                    line="So it behaved the same under both conditions. Did that hold on a second trial?"
                elif a.positive and b.positive:
                    line=(f"So {article(a.subject)} {a.token} {speak_condition(a.condition)}, "
                          f"but {b.token} {speak_condition(b.condition)}. Did you see that difference again?")
                else:
                    line=(f"Keep those conditions apart: {speak_condition(a.condition)}, and "
                          f"{speak_condition(b.condition)}. Did you get that difference more than once?")
                reply,key=line,"contrast"
            elif len(fresh)>1:
                reply,key="Two observations, then. Did they occur together, or did one precede the other?","parallel"
            else:
                r=fresh[0]
                if r.condition:
                    reply,key=(f"That is worth noting, especially {speak_condition(r.condition)}. "
                               "What happens under the other conditions?"),"conditional_observation"
                else:
                    reply,key=(f"Tell me what was happening to {article(r.subject)} just beforehand.", "single_observation")
            working=replace(working,pending="repeat")
        focus=[]
        for i,p in enumerate(pieces):
            if i in used or _QUOTED.search(p):
                continue
            body=clean(p)
            cause=_CAUSE_CHOICE.fullmatch(body)
            r_terms={word for r in working.reports for word in r.subject.split()}
            if cause and thread and any(word in r_terms for word in (cause["a"].lower().split()+
                                                                   cause["b"].lower().split())):
                focus.append((i,"It might be either. Keep one the same and alter the other; then see whether the difference remains.","separate_causes"))
                continue
            if not p.endswith("?"):
                continue
            recall=_RECALL.fullmatch(body)
            if recall and thread:
                rows=[x for x in working.reports if x.subject==recall["object"].lower()]
                if rows:
                    focus.append((i," ".join(map(reply_recall,rows[-2:])),"recall_report"))
            elif _NEXT.fullmatch(body) and (thread or fresh) and working.reports:
                r=next((x for x in reversed(working.reports) if x.subject==working.target),working.reports[-1])
                if working.same:
                    say=f"I'd vary one condition at a time and keep a separate note of what {article(r.subject)} does."
                elif all(not x.positive for x in working.reports):
                    say="Neither account gives us the change we were trying to explain. Put that right before we look for a cause."
                elif not r.positive:
                    say=f"I'd keep the corrected account of {article(r.subject)} separate from anything we haven't checked."
                else:
                    say=f"I'd compare what {article(r.subject)} does under each condition before explaining it."
                focus.append((i,say,"next_step"))
            elif _CHANCE.fullmatch(body) and thread and (working.trials or repeated or working.same):
                # A pending request alone doesn't license saying chance has been excluded.
                say=("Chance is less persuasive when the result recurs. That still doesn't establish the cause."
                     if working.same else "I wouldn't say yet. Did each trial give the same result?")
                if working.target and len({r.subject for r in working.reports})>1:
                    say=f"On {article(working.target)}: "+say[0].lower()+say[1:]
                if repeated and working.variation and not working.variation.casefold().startswith("the same "):
                    say="You tried it again and changed a part. "+say
                focus.append((i,say,"chance"))
            elif i in repeat_questions:
                if repeated or working.same or (thread and working.pending=="result"):
                    continue
                focus.append((i,"A mistake can happen once as easily as a discovery. Did it happen again?","request_repeat"))
                working=replace(working,pending="repeat")
        # Keep the active thread across one short acknowledgement, but not a pivot.
        if not reply and not focus:
            if thread and thread.ttl>1 and len(pieces)==1 and re.fullmatch(
                    r"(?:quite|i see|very well|thank you)",clean(pieces[0]),re.I):
                self.observations=replace(thread,ttl=thread.ttl-1)
            return super().turn(raw)
        out=[]
        if focus:
            i, line, qkey=focus[0]
            used.add(i)
            # Direct consequence supersedes a generic acknowledgement, except for an
            # actual contradiction or needed referent repair.
            if key in {"named_revision","clarify_reference"}:
                out.append((first_source or 0,reply))
            elif key in {"contrast","parallel"} and qkey=="next_step":
                # A specific question takes priority over eliciting another trial.
                # Regive neither the visitor's entire account nor an unrelated question.
                working=replace(working,pending=None)
            out.append((i,line))
            key=qkey if key not in {"named_revision","clarify_reference"} else key
        elif reply:
            out.append((first_source or 0,reply))
        companion=None
        for i,p in enumerate(pieces):
            if i in used:
                continue
            candidate=recognize(p,None)
            if candidate and candidate.key in {"seat","set_down","stay","thanks","welcome","warm","time",
                                              "air_open","air_shut","visitor_offer"} and len(out)<2:
                companion=candidate
                used.add(i)
                out.append((i,candidate.lines[0]))
        other_questions=[i for i,p in enumerate(pieces) if i not in used and p.endswith("?") and not _QUOTED.search(p)]
        if other_questions:
            out.append((len(pieces),"I haven't an answer to the other question."))
        line=" ".join(s for _,s in sorted(out,key=lambda pair:pair[0]))
        # Unlike the old broad wildcard, unrelated unanswered questions prevent a later
        # pronoun from being bound to today's evidence by accident.
        return self._observation_reply(raw,line,None if other_questions else replace(working,ttl=2),
                                       used,pieces,key,start,companion)
