"""Frozen fresh wording and response-conditioned visitor policy.

Development assessment only: the evaluator is authored, not a blind human.
Keep this file unchanged after first measurement. If examples are used to
train a candidate, reclassify them as regression rather than holdout evidence.
The visitor chooses only from public spoken dialogue, never private state or
route tags. The paired control replays the exact candidate-side utterances.
"""
from hashlib import sha256
import json
import re
import unittest
from pach import Individual
from pach_unified import ConversationAccessVisit, RecollectionVisit

# Six independent visitor motivations. The remarks are deliberately not
# harvested from the recognition bank or previous regression prompts.
SCENES = (
    ("arrival", (
        "I hope I haven't interrupted anything important.",
        "The path up here is rather rough underfoot.",
        "I nearly turned back at the gate, as a matter of fact.",
        "Your rooms are not at all what I had expected.",
        "It is pleasantly quiet in here.",
        "My house is never quiet before midnight.",
        "I sometimes wonder how one manages to get anything done.",
        "My wife says I bring my work home with me.",
        "Perhaps I ought to take a holiday.",
        "I don't suppose I should know what to do with myself.",
    )),
    ("literary_shop", (
        "I have been in the book trade for fifteen years.",
        "A gentleman came into my shop last week and asked for something improving.",
        "I couldn't help thinking that he required a great deal of improvement.",
        "He bought a volume solely because it matched his curtains.",
        "I confess that rather annoyed me.",
        "The books I like best are seldom the ones I sell most readily.",
        "Do you ever find yourself disagreeing with a dead author?",
        "One can hardly write to complain.",
        "I keep a little pile of books that I never lend.",
        "It is curious how attached one becomes to such things.",
    )),
    ("science", (
        "I am not particularly learned, but I have always been curious.",
        "It strikes me that a man can know a great deal and still be a fool.",
        "What is the most surprising thing you have noticed in your work?",
        "I should have thought a failure would be terribly discouraging.",
        "I suppose that depends on what one expected in the first place.",
        "Have you ever been quite certain and then discovered you were mistaken?",
        "I find it embarrassing to change my mind in front of people.",
        "There must be a temptation to keep an unfortunate result to oneself.",
        "Would you rather be right or discover something new?",
        "I hadn't considered those as two different things.",
    )),
    ("personal", (
        "My father had rather peculiar ideas about what I ought to become.",
        "He wanted me to go into the church.",
        "We were on poor terms for a number of years.",
        "I wish we had been able to talk more freely.",
        "I came to understand him rather better after I had children.",
        "Do you think people become less obstinate with age?",
        "There are certain things I find harder to forgive than I once did.",
        "I wonder whether one can know another person terribly well.",
        "Sometimes a silence is more disagreeable than an argument.",
        "I hope I haven't become too personal.",
    )),
    ("social", (
        "I was invited to a dreadfully solemn dinner on Thursday.",
        "Everyone seemed to be waiting for somebody else to say something.",
        "A rather pompous fellow spent half the evening describing his new house.",
        "I was tempted to ask whether he had actually built any of it.",
        "One does meet some extraordinary people.",
        "I imagine you have little patience for that sort of company.",
        "I should like to see you at such a dinner.",
        "What sort of person really gets on your nerves?",
        "I hope I'm not one of them.",
        "You have a rather disconcerting way of putting things.",
    )),
    ("departure", (
        "I have enjoyed this evening rather more than I anticipated.",
        "I don't believe we have agreed about very much.",
        "That need not be a bad thing, I suppose.",
        "If I come this way again, might I call?",
        "I could bring something from the shop next time.",
        "I must not promise anything I cannot find.",
        "Good heavens, look at the time.",
        "I should be getting home before the rain starts.",
        "It has been a pleasure making your acquaintance.",
        "Good night, Doctor.",
    )),
)
# React to actual questions rather than blindly taking the next planned
# statement. One opportunity per scene prevents a single stock question
# from derailing the full visit. These replies belong to the visitor role.
ANSWERS = (
    (r"what brings you|what brought you|why (?:have you come|are you here)", "I was curious to meet you. We have a mutual acquaintance in the village."),
    (r"have you come far|did you walk|how far|was the (?:journey|road)", "Only from the village. I took the longer road by mistake."),
    (r"what (?:do you|sort of .* do you) (?:read|like|enjoy|prefer)|do you read", "Mostly novels, though I have a weakness for old travel journals."),
    (r"what (?:do you|would you) (?:think|consider|say)|what would satisfy you", "I am not sure. I would want to see it for myself before deciding."),
    (r"what (?:happened|became)|what did (?:he|she|they|you) do", "Nothing dramatic, I am afraid. We went our separate ways."),
    (r"do you (?:find|enjoy|like)|are you (?:fond|interested)", "Rather more than I used to, although I could not quite tell you why."),
    (r"have you (?:seen|read)|do you know", "Not to my knowledge. Is it something you particularly recommend?"),
)
def respond_to_question(spoken):
    if not spoken.rstrip().endswith("?"):
        return None
    # Only inspect the final spoken question.
    last = re.split(r"[.!?]\s+", spoken.rstrip())[-1].lower()
    for pattern, answer in ANSWERS:
        if re.search(pattern, last):
            return answer
    return None

def run_visit(cls, replay=None):
    visitor = cls(Individual(), "Mr. Bell")
    rows = []
    def exchange(scene, text, chosen_by):
        reply, trace = visitor.turn(text)
        rows.append(dict(scene=scene, turn=len(rows)+1, visitor=text,
                         pretorius=reply, route=trace.get("route"),
                         calls=trace.get("calls"), chosen_by=chosen_by))
        return reply
    if replay is not None:
        for row in replay:
            exchange(row["scene"], row["visitor"], "paired_replay")
    else:
        for scene, prompts in SCENES:
            answered = False
            for prompt in prompts:
                reply = exchange(scene, prompt, "scene")
                follow = respond_to_question(reply) if not answered else None
                if follow:
                    exchange(scene, follow, "spoken_question")
                    answered = True
    return rows

def summarize(rows):
    repairs = sum(r["route"] == "repair" for r in rows)
    streak = longest = 0
    counts = {}
    for row in rows:
        streak = streak+1 if row["route"] == "repair" else 0
        longest = max(streak, longest)
        counts[row["pretorius"]] = counts.get(row["pretorius"], 0)+1
    return dict(turns=len(rows), repairs=repairs, longest_repair=longest,
                repeated_exact_replies=sum(n-1 for n in counts.values()),
                calls=sum(r["calls"] or 0 for r in rows),
                response_conditioned=sum(r["chosen_by"] == "spoken_question" for r in rows))

class FreshConversationAssessment(unittest.TestCase):
    def test_frozen_response_conditioned_visit(self):
        candidate = run_visit(RecollectionVisit)
        control = run_visit(ConversationAccessVisit, candidate)
        self.assertGreaterEqual(len(candidate), 60)
        self.assertEqual([r["visitor"] for r in candidate], [r["visitor"] for r in control])
        for label, rows in (("candidate", candidate), ("access_control", control)):
            self.assertEqual(0, summarize(rows)["calls"])
            for row in rows:
                self.assertIsNotNone(row["calls"])
                print("FRESH_VISIT", label, json.dumps(row, ensure_ascii=True))
            print("FRESH_RESULT", label, json.dumps(summarize(rows)))
        print("FRESH_INPUT_SHA256", sha256(json.dumps([r["visitor"] for r in candidate]).encode()).hexdigest())
        # Failure rate and qualitative scoring are measured, not asserted.
        # A successful harness run does not qualify the character.

if __name__ == "__main__":
    unittest.main()
