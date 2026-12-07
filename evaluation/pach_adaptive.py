"""Deterministic, response-contingent visitor policy; not human evaluation."""
import argparse
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pach import Individual, Ollama
from pach_scientist_voice import ScientistVoiceVisit, SCIENTIST_MODE
from pach_listening import ListeningVisit, LISTENING_MODE

ROOT = Path(__file__).parent
REPAIR = re.compile(r"\b(?:i (?:do not|don't) follow|put the difficulty|which part do you|what is it you want to find out|i (?:cannot|can't) assist)\b", re.I)
META = re.compile(r"\b(?:language model|chatbot|fictional character|i (?:am|was) not a scientist|you are a liar)\b", re.I)
ACK = re.compile(r"^(?:yes|no|quite|certainly|very well|of course|i see|i agree|i disagree)\b", re.I)

class Visitor:
    def __init__(self, profile, cards):
        self.profile, self.cards = profile, cards
        self.index = 0
        self.previous = None
        self.used = set()

    def next(self, reply=None):
        """Select the next turn using the actual previous reply, never a golden answer."""
        n = self.index
        if n >= 30:
            raise StopIteration
        if n and not isinstance(reply, str):
            raise ValueError("actual previous reply required")
        self.index += 1
        if n == 0:
            return self.profile["hello"], "arrival", None
        if n == 29:
            return self.profile["bye"], "departure", None
        topic_index, stage = divmod(n - 1, 4)
        key = self.profile["topics"][topic_index]
        card = self.cards[key]
        if stage == 0:
            self.used.clear()
            self.previous = None
            return card["opening"], "new_topic", key
        if META.search(reply):
            self.previous = reply
            return "I beg your pardon? I was speaking about the matter I just mentioned.", "role_break_repair", key
        if REPAIR.search(reply) or not reply.strip():
            if "answer" not in self.used:
                self.used.add("answer")
                self.previous = reply
                return card["answer"], "rephrase_after_repair", key
        if reply == self.previous:
            self.previous = reply
            return "You said that a moment ago. I meant something a little different.", "repeat_repair", key
        self.previous = reply
        if "?" in reply:
            # Only answer a question if the question segment has a matching
            # domain cue. Do not supply undisclosed facts for unrelated questions.
            question = reply.rsplit("?", 1)[0].rsplit(".", 1)[-1]
            for i, (pattern, detail) in enumerate(card["details"]):
                if i not in self.used and re.search(pattern, question, re.I):
                    self.used.add(i)
                    return detail, "answer_matched_question", key
            if "answer" not in self.used:
                self.used.add("answer")
                return card["answer"], "answer_unresolved_question", key
            return "I'm not sure I can tell you more about that.", "decline_unanswerable_question", key
        if stage == 3:
            return card["close"], "close_after_statement", key
        if "challenge" not in self.used and (ACK.match(reply) or stage == 2):
            self.used.add("challenge")
            return card["challenge"], "challenge_after_statement", key
        if "answer" not in self.used:
            self.used.add("answer")
            return card["answer"], "elaborate_after_statement", key
        return card["close"], "acknowledge_after_statement", key

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cohort", type=int, choices=(1,2), required=True)
    ap.add_argument("--mode", choices=(SCIENTIST_MODE, LISTENING_MODE), required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = json.loads((ROOT / "pach_adaptive_goals.json").read_text(encoding="utf-8"))
    cards = {c["key"]: c for c in data["cards"]}
    profiles = [p for p in data["visitors"] if p["cohort"] == args.cohort]
    assert len(profiles) == 4
    generator = Ollama(args.model)
    visit_class = ListeningVisit if args.mode == LISTENING_MODE else ScientistVoiceVisit
    individual = Individual()
    with args.output.open("x", encoding="utf-8") as out:
        for p in profiles:
            visitor = Visitor(p, cards)
            pretorius = visit_class(individual, p["key"], args.mode, generator)
            reply = None
            for turn in range(1, 31):
                q, decision, topic = visitor.next(reply)
                reply, trace = pretorius.turn(q)
                row = {"cohort": args.cohort, "visitor": p["key"], "mode": args.mode,
                       "turn": turn, "topic": topic, "visitor_decision": decision,
                       "input": q, "reply": reply, "trace": trace}
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()

if __name__ == "__main__":
    main()
