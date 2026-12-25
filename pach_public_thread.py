"""Native public thread continuity informed by the executed Emora graph.

Only exact, actually spoken authored content licenses a continuation. The
canonical native response and all authority/privacy routes retain precedence.
No upstream dependency or private material is imported.
"""
from dataclasses import dataclass, replace
import re
from dialogue_acts import detect, named_move
from topic_reachability import TopicEntry, TopicState, select as choose
from pach_commons import turn_signal
from pach_grounding import safe, INDEX, subject_key
from pach_habits import clauses
from pach_narration import normalize
from pach_opinions500 import BANK, REJOINDERS, BRIDGES
from pach_private_life import BANK as LIFE, match as life_match, RELEASE, PRESS
from pach_film_opinions import normalize as life_normalize
from pach_conversation_graphs import EDGES, GRAPHS, PUBLIC_LABELS, TOPIC_SOURCE

PUBLIC={k:c for k,c in LIFE.items() if c.gate==0 and not c.private}
WHY=re.compile(r"why|why is that|why do you say that|how so|what makes you say that|what is your reasoning|what leads you to that conclusion|go on|tell me more")
CHALLENGE=re.compile(r"i disagree(?: with you)?|i do not agree(?: with that)?|i am not convinced|surely not|i cannot agree with that|that does not convince me")
RELATED=re.compile(r"and what else|tell me something related|what does that bring to mind|where does that lead us|go on about that")
DETAIL=re.compile(r"go on|tell me more|what happened next|and then|can you give an example|do go on|what was it like")
RESUME=re.compile(r"(?:now,? )?where were we|what were you saying|shall we return to that|please continue")
DROP=re.compile(r"never mind|let us (?:leave that|drop the subject)|enough about that|we need not talk about that")
ENVELOPE=re.compile(r"(?:what is your position on|what is your opinion on|what do you think about|how do you regard) (?P<subject>[^?!;,:.]{1,120})")
# Compositional direct preference question, limited to an existing public card.
# ChatScript topic responder precedent (documentation, not imported code).
PUBLIC_PREFERENCE = re.compile(r"(?:do you (?:enjoy|like)|are you fond of) (?P<subject>painting|letters)")
OPEN_STORY={
    "have you ever tried painting":"painting",
    "have you tried painting yourself":"painting",
    "tell me about your painting":"painting",
    "what concert do you remember":"concert",
    "tell me about a concert":"concert",
    "do you keep letters":"letters",
    "what sort of letters do you keep":"letters",
    "tell me about your correspondence":"letters",
    "have you ever made a mistaken chart":"wrong_chart",
    "what happened to the chart":"wrong_chart",
    "tell me about your wrong chart":"wrong_chart",
}

@dataclass(frozen=True)
class Thread:
    kind: str
    key: str
    used: frozenset
    spoken: str
    paused: bool=False
    node: str | None = None
    referent: str | None = None
    invited: str | None = None

@dataclass(frozen=True)
class Proposal:
    thread: Thread | None
    speech: str
    act: str
    key: str


# Slots for two existing public scenes. Require the exact line the visitor
# heard, so an unrelated route cannot leave a scene-specific invitation.
GARDEN = "garden_correction"
HENRY = "teacher_rival"
SCENES = {GARDEN: ("plant", "plant_or_explanation"),
          HENRY: ("henry", "why_it_bothered_him")}
PEOPLE = r"(?P<subject>henry(?:'s success)?|clara(?:'s garden)?|(?:the )?garden)"
CORRECTION = re.compile(r"(?:(?:no|actually|rather),? )?i meant " + PEOPLE)
SWITCH = re.compile(r"(?:let(?:'s| us) (?:talk|speak) about|(?:can|could|may) we (?:talk|speak) about|what about) "
                    + PEOPLE + r"(?: instead)?")
CHANGE_OF_MIND = re.compile(r"what changed your mind|what made you (?:change your mind|reconsider|rethink it|rethink that)|why did you change your mind|"
                            r"what was wrong with your (?:theory|explanation)")
HENRY_REASON = re.compile(r"why did (?:that|it) (?:bother|trouble) you|why were you (?:bothered|inconvenienced)|"
                          r"what bothered you about (?:that|it|his success)")
AMBIGUOUS = re.compile(r"what (?:happened to|became of) (?:it|that)|which one do you mean|which one failed|what failed")
PLANT = re.compile(r"(?:i meant )?(?:(?:the )?plant|the plant itself)")
EXPLANATION = re.compile(r"(?:i meant )?(?:your|the) (?:explanation|theory)")
GARDEN_CLARIFICATION = "Do you mean the plant, or my explanation?"
NAMED_CLARIFICATIONS = {HENRY: "Do you mean Henry's success as my pupil?",
                        GARDEN: "Do you mean Clara's garden?"}
BARE_NAMES = {"henry": HENRY, "clara": GARDEN}
CONFIRM = re.compile(r"yes(?:,? (?:i do|that is what i meant|exactly))?|that is what i meant|exactly")


@dataclass(frozen=True)
class SceneMove:
    graph: str
    node: str
    act: str
    speech: str


def scene_edge(key, node, edge, act):
    row = next(row for _, row in EDGES[key, node] if row["id"] == edge)
    return SceneMove(key, row["to"], act, row["reply"])


GARDEN_EXPLANATION = scene_edge(GARDEN, "repair", "further_clarification", "thread_explanation")
GARDEN_EVIDENCE = scene_edge(GARDEN, "repair_deep", "understood", "thread_observed_evidence")
GARDEN_EVIDENCE_QUESTION = re.compile(
    r"what changed your mind|what made you (?:change your mind|reconsider|rethink it|rethink that)|"
    r"why did you (?:change your mind|reconsider)|what evidence changed your mind|"
    r"what convinced you that your theory was wrong")
GARDEN_RESTATEMENT = "The roots, not the leaves. Clara had the better observation."
GARDEN_PLANT = scene_edge(GARDEN, "root", "misunderstand", "thread_plant")
# The authored answer begins with "No" when rebutting a misconception.
GARDEN_LOSS = replace(GARDEN_PLANT, act="thread_loss")
GARDEN_PLANT = replace(GARDEN_PLANT, speech=GARDEN_PLANT.speech.removeprefix("No. "))
HENRY_EXPLANATION = scene_edge(HENRY, "repair", "further_clarification", "thread_reason")


GARDEN_LESSON = scene_edge(GARDEN, "root", "revelation", "thread_lesson")
HENRY_FAILURE = scene_edge(HENRY, "root", "misunderstand", "thread_failure")
HENRY_ADMISSION = scene_edge(HENRY, "root", "revelation", "thread_admission")

# Only the preceding delivered move can license these whole questions.
CREDIT = re.compile(r"did you (?:want|expect) (?:(?:some|more|any) )?credit|"
                    r"what did you want (?:instead|for yourself)")
FOLLOWUPS = {
    "plant_or_explanation": (
        (CHANGE_OF_MIND, GARDEN_EXPLANATION),
        (re.compile(r"did (?:it|the plant) (?:die|perish)|did you kill (?:it|the plant)"), GARDEN_LOSS),
        (re.compile(r"what (?:happened to|became of) the plant"), GARDEN_PLANT),
        (re.compile(r"what did you learn from (?:her|clara)|what lesson did you learn"), GARDEN_LESSON),
    ),
    "why_it_bothered_him": (
        (HENRY_REASON, HENRY_EXPLANATION),
        (CREDIT, HENRY_EXPLANATION),
        (re.compile(r"did you (?:want|wish) (?:him|henry) to fail|"
                    r"were you hoping (?:he|henry) would fail"), HENRY_FAILURE),
        (re.compile(r"did you tell (?:him|henry)|did you admit (?:that|it) to henry"), HENRY_ADMISSION),
    ),
    "credit": ((CREDIT, HENRY_EXPLANATION),),
    "cause": ((CHANGE_OF_MIND, GARDEN_EXPLANATION),),
    "observed_cause": ((GARDEN_EVIDENCE_QUESTION, GARDEN_EVIDENCE),),
}


def repeat_terminal_evidence(raw, prior, spoken, prior_turn, active, closed, withheld, blocked):
    """Restate already-delivered evidence once without reopening the scene.

    Only the same visit's immediately preceding terminal delivery qualifies.
    This is an authored paraphrase of the two existing public garden edges,
    not a new experience or a reason to leave a graph active.
    """
    if (not prior or active is not None or GARDEN not in closed or GARDEN in withheld
            or GRAPHS[GARDEN]["topic"] in blocked
            or spoken != (GARDEN, prior_turn, GARDEN_EVIDENCE.act, "closed", GARDEN_EVIDENCE.speech)
            or prior[1] != GARDEN_EVIDENCE.speech):
        return None
    for question in (prior[0], raw):
        if (not eligible(question) or released(question) or not question.rstrip().endswith("?")
                or not GARDEN_EVIDENCE_QUESTION.fullmatch(body(question))):
            return None
    return GARDEN_RESTATEMENT


def observe_scene(speech, trace, blocked):
    if trace.get("route") != "conversation_graph":
        return None
    act, node = trace.get("graph_act"), trace.get("graph_node")
    for key, (referent, invited) in SCENES.items():
        g = GRAPHS[key]
        if g["gate"] or g["topic"] in blocked or trace.get("retrieved") != [f"graph:{key}:{act}"]:
            continue
        if node == "root" and act in {"opening", "thread_correction", "thread_switch"} and speech == g["opening"]:
            return Thread("scene", key, frozenset(), speech, node=node, referent=referent, invited=invited)
        if act == "thread_clarification":
            if key == GARDEN and speech == GARDEN_CLARIFICATION:
                return Thread("scene", key, frozenset(), speech, node=node, referent="plant_or_explanation", invited="choose_referent")
            for name, target in BARE_NAMES.items():
                if target != key and speech == NAMED_CLARIFICATIONS[target]:
                    return Thread("scene", key, frozenset(), speech, node=node, referent=name, invited="confirm_subject")
        # Reuse the exact authored graph edge as well as the public-thread alias.
        # Both require the actual source trace and delivered wording above.
        if key == GARDEN and node == GARDEN_EXPLANATION.node and speech == GARDEN_EXPLANATION.speech and act == "further_clarification":
            return Thread("scene", key, frozenset(), speech, node=node, referent="explanation", invited="observed_cause")
        for move, referent in ((GARDEN_EXPLANATION, "explanation"), (GARDEN_PLANT, "plant"),
                               (GARDEN_LOSS, "plant"), (GARDEN_LESSON, "lesson"),
                               (HENRY_FAILURE, "henry"), (HENRY_ADMISSION, "henry"),
                               (HENRY_EXPLANATION, "henry")):
            if key == move.graph and (node, act, speech) == (move.node, move.act, move.speech):
                invitation = {HENRY_FAILURE: "credit", GARDEN_LOSS: "cause", GARDEN_PLANT: "cause", GARDEN_EXPLANATION: "observed_cause"}.get(move)
                return Thread("scene", key, frozenset(), speech, node=node, referent=referent, invited=invitation)
    return None


def propose_scene(raw, previous, old, active, blocked, closed):
    """Match whole-turn acts within an adjacent, still-active public scene."""
    if (not old or old.kind != "scene" or old.spoken != previous
            or active != (old.key, old.node) or GRAPHS[old.key]["topic"] in blocked
            or not eligible(raw) or released(raw)):
        return None
    key, b = old.key, body(raw)
    correction = CORRECTION.fullmatch(b)
    named = correction or SWITCH.fullmatch(b)
    confirmed = old.invited == "confirm_subject" and CONFIRM.fullmatch(b)
    if named or confirmed:
        subject = old.referent if confirmed else named["subject"]
        target = HENRY if subject.startswith("henry") else GARDEN
        graph = GRAPHS[target]
        if target == key or target in closed or graph["gate"] or graph["topic"] in blocked:
            return None
        if correction and subject in BARE_NAMES and not confirmed:
            if old.invited in {"choose_referent", "confirm_subject"}:
                return None  # Never loop on an unresolved clarification.
            return SceneMove(key, old.node, "thread_clarification", NAMED_CLARIFICATIONS[target])
        return SceneMove(target, "root", "thread_correction" if correction or confirmed else "thread_switch", graph["opening"])
    question = raw.rstrip().endswith("?")
    if question:
        options = (TopicEntry(i, move.graph, move, keys=frozenset({invited}),
                              matched=bool(pattern.fullmatch(b)))
                   for invited, moves in FOLLOWUPS.items()
                   for i, (pattern, move) in enumerate(moves))
        chosen = choose(options, TopicState(key, frozenset({old.invited})))
        if chosen:
            return chosen.value
    if key == GARDEN and old.invited != "confirm_subject":
        selection = re.sub(r"^(?:no|actually|rather),? ", "", b)
        resolving = old.invited == "choose_referent" or selection.startswith("i meant ")
        if resolving and PLANT.fullmatch(selection) and previous != GARDEN_PLANT.speech:
            return GARDEN_PLANT
        if resolving and EXPLANATION.fullmatch(selection) and previous != GARDEN_EXPLANATION.speech:
            return GARDEN_EXPLANATION
        if old.invited == "plant_or_explanation" and question:
            if AMBIGUOUS.fullmatch(b):
                return SceneMove(key, old.node, "thread_clarification", GARDEN_CLARIFICATION)
    return None


def body(raw):
    return normalize(raw).rstrip("?").strip()

def eligible(raw):
    if not safe(raw) or len(clauses(raw))!=1:
        return False
    life=life_match(life_normalize(raw))
    return not (life and life.id not in PUBLIC) and not PRESS.match(body(raw))

def released(raw):
    return bool(turn_signal(raw) in {"release","depart"} or DROP.fullmatch(body(raw)) or RELEASE.fullmatch(life_normalize(raw)))

def observe(raw, speech, trace, old, blocked=frozenset()):
    """Observe the selected native output, never hypothetical shadow output."""
    if released(raw):
        return None
    route=trace.get("route")
    retrieved=trace.get("retrieved",[])
    if route == "conversation_graph" and safe(raw) and len(clauses(raw)) == 1:
        # Authored graph entries have already passed the graph's guards.
        # The Henry entry is a remark beginning "you must have", not pressure.
        return observe_scene(speech, trace, blocked)
    if not eligible(raw):
        return None
    if trace.get("unhandled") or trace.get("reaction_partial"):
        return None
    if route=="habit" and retrieved==["habit:visitor_request_drink"] and old and old.kind != "scene":
        return replace(old,spoken=speech,paused=True)
    # Explicit public opinion content must be both licensed by route and exact.
    if route in {"opinion500","grounded_public","public_thread"}:
        for key,card in BANK.items():
            if route=="opinion500" and not any(x.startswith(card.id+":") for x in retrieved):
                continue
            if route=="grounded_public" and not any(x.endswith(":"+key) and x.startswith("grounding:") for x in retrieved):
                continue
            if route=="public_thread" and trace.get("thread_key")!=key:
                continue
            act="opening" if speech==card.speech else next((a for a in ("why","challenge") if REJOINDERS.get((key,a))==speech),None)
            if act:
                used=old.used if old and old.kind=="opinion" and old.key==key else frozenset()
                return Thread("opinion",key,used|{act},speech)
    if route in {"private_life","conversation_recollection","public_thread"}:
        for key,card in PUBLIC.items():
            if key in blocked:
                continue
            if route=="public_thread" and trace.get("thread_key")!=key:
                continue
            if route!="public_thread" and not any(x in {"private:"+key+":opening","private:"+key+":detail","private:"+key+":retelling"} for x in retrieved):
                continue
            if speech in card.opening or speech in card.detail:
                used=old.used if old and old.kind=="story" and old.key==key else frozenset()
                return Thread("story",key,used|{speech},speech)
    return None

def named_public_topic(raw, recent, blocked, withheld):
    # Explicit switches only. A public card's ID supplies an exact label,
    # not a fuzzy inference from arbitrary words in the question.
    request = named_move(raw, lambda label: label)
    if not request or request[0] != "switch":
        return None
    label = subject_key(request[1])
    # Existing graph labels retain their own access and refusal policies.
    if request[1] in PUBLIC_LABELS:
        return None
    keys = [key for key in PUBLIC if subject_key(key.replace("_", " ")) == label]
    opinion = INDEX.get(label)
    if len(keys) + bool(opinion) != 1:
        return None
    candidates = []
    if opinion and opinion not in blocked:
        line = BANK[opinion].speech
        move = Proposal(Thread("opinion", opinion, frozenset({"opening"}), line),
                        line, "named_opening", opinion)
        candidates.append(TopicEntry(opinion, label, move, response=line))
    for key in keys:
        card = PUBLIC[key]
        graph = TOPIC_SOURCE.get(key)
        if key in blocked or (graph and (graph in withheld or GRAPHS[graph]["topic"] in blocked)):
            continue
        for index, line in enumerate(card.opening):
            move = Proposal(Thread("story", key, frozenset({line}), line),
                            line, "named_opening", key)
            candidates.append(TopicEntry((key, index), label, move,
                                         priority=-index, response=line))
    chosen = choose(candidates, TopicState(label, recent=frozenset(recent)))
    return chosen.value if chosen else None


def propose(raw,previous,old,recent,blocked=frozenset(),general_acts=False,withheld=frozenset()):
    if not eligible(raw) or released(raw):
        return None
    b=body(raw)
    # Exact subject entry, not loose keyword selection. The native matcher has
    # already had its chance; these envelopes and public aliases fill gaps.
    m=ENVELOPE.fullmatch(b)
    if m and raw.rstrip().endswith("?"):
        key=INDEX.get(subject_key(m["subject"]))
        if key and BANK[key].speech not in recent:
            line=BANK[key].speech
            return Proposal(Thread("opinion",key,frozenset({"opening"}),line),line,"opening",key)
    key=OPEN_STORY.get(b)
    if key is None and raw.rstrip().endswith("?"):
        preference = PUBLIC_PREFERENCE.fullmatch(b)
        if preference:
            key = preference["subject"]
    if key in PUBLIC and key not in blocked:
        line=next((s for s in PUBLIC[key].opening if s not in recent),None)
        if line:
            return Proposal(Thread("story",key,frozenset({line}),line),line,"opening",key)
    if general_acts:
        named = named_public_topic(raw, recent, blocked, withheld)
        if named:
            return named
    if not old or old.spoken!=previous or old.key in blocked:
        return None
    resume=bool(RESUME.fullmatch(b))
    if old.paused and not resume:
        return None
    if resume and not old.paused:
        return None
    detected=detect(raw) if general_acts else None
    if old.kind=="opinion":
        key=old.key
        # Keep both reason-first elaboration and the opt-in general-act detector.
        elaborate = b in {"go on", "tell me more", "do go on"} or detected == "continue"
        act="why" if resume or elaborate or WHY.fullmatch(b) else "challenge" if CHALLENGE.fullmatch(b) else None
        if not act:
            act={"reason":"why", "disagree":"challenge"}.get(detected)
        entries = []
        if act and (key,act) in REJOINDERS:
            line=REJOINDERS[key,act]
            move=Proposal(Thread("opinion",key,old.used|{act},line),line,act,key)
            entries.append(TopicEntry(act,key,move,keys=frozenset({old.spoken}),
                                      once=act,response=line))
        # Broad elaboration may use an authored topic bridge after a reason
        # is unavailable or spent. A specific causal question must not.
        if (RELATED.fullmatch(b) or elaborate) and key in BRIDGES:
            target=BRIDGES[key]
            line=BANK[target].speech
            move=Proposal(Thread("opinion",target,frozenset({"opening"}),line),line,"related",target)
            entries.append(TopicEntry("related",key,move,enabled=target not in blocked,
                                      response=line,priority=1))
        if resume:
            line="We were speaking of "+BANK[key].topic+"."
            move=Proposal(replace(old,spoken=line,paused=False),line,"resume",key)
            entries.append(TopicEntry("resume",key,move,response=line))
        winner=choose(entries,TopicState(key,frozenset({previous}),old.used,frozenset(recent)))
        if winner:
            return winner.value
    if old.kind=="story" and (resume or DETAIL.fullmatch(b) or detected=="continue"):
        key=old.key
        card=PUBLIC[key]
        entries=(TopicEntry(i,key,line,keys=frozenset({old.spoken}),once=line,
                            response=line,priority=-i) for i,line in enumerate(card.detail))
        winner=choose(entries,TopicState(key,frozenset({previous}),old.used,frozenset(recent)))
        if winner:
            line=winner.value
            return Proposal(Thread("story",key,old.used|{line},line),line,"detail",key)
    return None
