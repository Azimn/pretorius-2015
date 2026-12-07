"""Opt-in conversation pilot over the existing native ChatScript character."""
from dataclasses import asdict
import json
from pathlib import Path
from queue import Empty, Queue
import re
from threading import Thread
from time import monotonic

from proposal_semantics import assess
from visitor_followups import VisitorFollowups

CASE_PATH = Path(__file__).parent / "authored/dialogue/scenes/proposition_cases.json"
CLOSE = re.compile(r"(?:^|[.!?]\s*)(?:good ?night|goodbye|farewell)(?:\s*,?\s*doctor)?\s*[.!?]*\s*$|\b(?:i must be going|i ought to be going)\b", re.I)
DROP = re.compile(r"\b(?:never mind|leave (?:that|it|the .{1,15}) (?:alone|aside)|drop (?:it|that|the subject)|rather not discuss|talk about something else)\b", re.I)
REOPEN = re.compile(r"\b(?:back to|return to|tell me about|would you (?:tell|describe)|what happened to|what about your|which explanation)\b", re.I)
RETURN = re.compile(r"\b(?:back to|return to|which explanation)\b", re.I)
WHY = re.compile(r"^(?:why[?!. ]*$|(?:what|which) (?:evidence|clue)|(?:what|why) makes you|how (?:would|could|can|did) you (?:tell|know|check)|are you sure)", re.I)
PIVOT = re.compile(r"\b(?:but first|before that|before we go|by the way|on another subject|before you answer)\b", re.I)
REPAIR = re.compile(r"\b(?:that's not what i meant|that is not what i meant|you misunderstood|you've misunderstood|i meant something else)\b", re.I)


_ORDERED = re.compile(r"(?:and )?(?:the )?(former|latter|first|second)(?: one| explanation| possibility)?[?!. ]*$", re.I)


class TrialVisit:
    """Bounded story/evidence context. No writes to the native learner or biography."""

    def __init__(self, native, familiarity="visitor", idle_seconds=22, followups=False):
        self.native = native
        self.followups = VisitorFollowups() if followups else None
        self.alternatives = ()
        self.visitor_turn = 0
        self.familiarity = familiarity
        self.cases = json.loads(CASE_PATH.read_text(encoding="utf-8"))
        self.case = None
        self.known = set()
        self.last = ()
        self.closed = set()
        self.remembered = {}
        self.stage = 0
        self.quiet_since = 0
        self.idle_seconds = idle_seconds
        self.idle_count = 0
        self.idle_sent = False
        self.done = False
        self.native_stale = False

    def target(self, text):
        low = text.casefold()
        return next((k for k, v in self.cases.items()
                     if any(re.search(r"(?<!\w)"+re.escape(x)+r"(?!\w)", low) for x in v["entry"])), None)

    def open(self, key):
        self.alternatives = ()
        self.case = key
        self.known.add(key)
        self.closed.discard(key)
        self.stage = 0
        self.last = ()
        self.native_stale = True
        return self.cases[key]["open"], {"kind": "opened", "case": key}

    def enter(self, reply):
        for k, case in self.cases.items():
            if any(x.casefold() in reply.casefold() for x in case["native_anchor"]):
                self.alternatives = ()
                self.case = k
                self.known.add(k)
                self.closed.discard(k)
                self.stage = 0
                self.last = ()
                break

    def describe(self, result, case):
        label = next(h["label"] for h in case["hypotheses"] if h["id"] == result.hypothesis)
        notes = case["evidence"]
        proto = result.proposition
        issue = ([notes[k] for k in result.supports] + [notes[k] for k in result.contradicts])
        lead = {
            "supported": "That is the better explanation." if self.familiarity == "collaborator" else "Yes, that would account for it.",
            "mixed": "I can make part of it fit, but not all of it.",
            "contradicted": "No, I don't think that follows.",
            "unresolved": "Perhaps. I can't prove it.",
        }[result.judgment]
        if not issue:
            issue = [notes["no_touch"]] if self.case == "mirror" else [notes["no_inspection"]] if self.case == "vessel" else []
        if self.case == "mirror" and result.hypothesis == "opening" and proto.polarity:
            issue.append("It leaves the late hand unexplained.")
        return lead, label, issue

    def reply(self, q, now):
        if self.done:
            return "", {"kind": "ended"}
        self.visitor_turn += 1
        self.quiet_since = now
        self.idle_sent = False
        self.stage += 1
        target = self.target(q)
        if CLOSE.search(q):
            self.done = True
            return "Good night. Mind the step.", {"kind": "farewell"}
        if DROP.search(q):
            self.alternatives = ()
            if self.followups:
                self.followups.clear()
            if self.case and not (target and target != self.case):
                self.closed.add(self.case)
                self.case = None
                self.last = ()
            self.native_stale = True
            # Respect the second, different request in the same turn where one exists.
            end = q.split(".", 1)
            if len(end) == 2 and end[1].strip():
                q = end[1].strip()
                target = self.target(q)
            else:
                return ("Very well. We needn't talk about it.", {"kind": "released"})
        if target and REOPEN.search(q):
            if RETURN.search(q) and target in self.remembered and target not in self.closed:
                self.case = target
                self.last = self.remembered[target]
                self.alternatives = self.last
                self.stage = 0
                self.native_stale = True
                if not assess(q, self.cases[target], scoped=bool(self.followups)):
                    _, label, notes = self.describe(self.last[0], self.cases[target])
                    return ("We were considering " + label + ". " + " ".join(notes),
                            {"kind": "resumed", "case": target})
            else:
                return self.open(target)

        if self.case and self.stage > 6:
            self.case = None
            self.last = ()
            self.alternatives = ()
        if self.case and REPAIR.search(q) and self.last:
            self.last = ()
            self.alternatives = ()
            if self.followups:
                self.remembered.pop(self.case, None)
            self.native_stale = True
            return "I beg your pardon. I took that for a proposed explanation. What did you mean?", {"kind": "repair", "case": self.case}
        # Bounded semantic assessment is about the currently disclosed story,
        # not an invitation to inject facts from an undisclosed anecdote.
        if self.case and not PIVOT.search(q):
            case = self.cases[self.case]
            question = _ORDERED.fullmatch(q.strip()) if self.followups and q.rstrip().endswith("?") else None
            if question and len(self.alternatives) == 2:
                index = int(question[1].casefold() in {"latter", "second"})
                chosen = self.alternatives[index]
                lead, label, notes = self.describe(chosen, case)
                self.native_stale = True
                return (" ".join([f"If you mean {label}: {lead[0].lower()+lead[1:]}", *notes]),
                        {"kind": "evidence_followup", "case": self.case, "hypothesis": chosen.hypothesis})
            result = assess(q, case, scoped=bool(self.followups))
            if result:
                self.last = tuple(result)
                self.alternatives = self.last
                self.remembered[self.case] = self.last
                self.stage = 0
                self.native_stale = True
                rows = [self.describe(a, case) for a in self.last]
                if len(rows) > 1:
                    bits = [f"As for {label}: {lead[0].lower()+lead[1:]}" for lead, label, _ in rows]
                    observations = list(dict.fromkeys(note for _, _, notes in rows for note in notes))
                    # The opening alone cannot account for the hand, but a
                    # positively proposed double covers that observation jointly.
                    if any(a.hypothesis == "double" and a.proposition.polarity and a.supports
                           for a in self.last):
                        observations = [x for x in observations if x != "It leaves the late hand unexplained."]
                    text = " ".join(bits + observations)
                else:
                    lead, _, notes = rows[0]
                    text = " ".join([lead, *notes])
                return text, {"kind": "proposition", "case": self.case,
                              "assessments": [asdict(a) for a in self.last]}
            if self.last and WHY.search(q):
                notes = list(dict.fromkeys(note for a in self.last for note in self.describe(a, case)[2]))
                self.native_stale = True
                return (" ".join(notes) or "I've only a guess, not a demonstration.",
                        {"kind": "evidence_followup", "case": self.case})
        if self.followups:
            event = self.followups.handle(q, self.visitor_turn)
            if event:
                self.native_stale = True
                return event
        prior = self.case
        reply = self.native(q, self.native_stale)
        self.native_stale = False
        self.enter(reply)
        return reply, {"kind": "native", "case": self.case, "prior_case": prior}

    def idle(self, now):
        if (self.done or self.idle_sent or self.idle_count >= 2 or not self.case
                or not self.last or now - self.quiet_since < self.idle_seconds):
            return None
        self.idle_sent = self.native_stale = True
        self.idle_count += 1
        return self.cases[self.case]["aside"], {"kind": "idle_initiative", "case": self.case}


def interactive_foreground(native, out, familiarity, idle_seconds, followups=False):
    """Read one live visitor stream. Optional timed speech runs without a new input."""
    q = Queue()
    def read():
        import sys
        for line in sys.stdin:
            q.put(line.rstrip("\n"))
        q.put(None)
    Thread(target=read, daemon=True).start()
    trial = TrialVisit(native, familiarity, idle_seconds, followups)
    start = monotonic()
    with (out / "proposition-visit.jsonl").open("x", encoding="utf-8") as log:
        def emit(text, trace, input_=None):
            print("Pretorius: " + text, flush=True)
            log.write(json.dumps({"elapsed_seconds": round(monotonic()-start, 3),
                                  "input": input_, "reply": text, "trace": trace},
                                 ensure_ascii=False) + "\n")
            log.flush()
        emit(native("", False), {"kind": "opening"})
        print("Visitor: ", end="", flush=True)
        while not trial.done:
            try:
                turn = q.get(timeout=idle_seconds if idle_seconds > 0 else None)
            except Empty:
                event = trial.idle(monotonic())
                if event:
                    print(flush=True)
                    emit(*event)
                    print("Visitor: ", end="", flush=True)
                continue
            if turn is None or turn.strip().casefold()=="/quit":
                break
            if turn.strip():
                text, trace = trial.reply(turn.strip(), monotonic())
                emit(text, trace, turn.strip())
            if not trial.done:
                print("Visitor: ", end="", flush=True)
