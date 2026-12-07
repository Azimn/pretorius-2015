"""Continuous extended conversations and explicit subject-transfer checks.

Fixed authored development conversations, not a blind or adaptive evaluation.
Every spoken response and route is emitted to CI for qualitative review.
"""
import unittest
from pach import Individual
from pach_conversation_access import choose
from pach_unified import ConversationAccessVisit, UnifiedConversationVisit

VISITS = {
    "life_and_creation": [
        "What are you trying to discover?",
        "What do you think life is?",
        "What about growth?",
        "But crystals grow too.",
        "What about reproduction?",
        "Can something be alive without moving?",
        "What about nourishment?",
        "Why does organisation matter?",
        "How did life begin?",
        "What is a living cell?",
        "Could we create artificial life?",
        "What would count as proof of life?",
        "Could it think for itself?",
        "What if the creature disobeys?",
        "Would you be responsible for the creature?",
        "But what if the creature suffers?",
        "What if the creature dies?",
        "Where would you draw the line?",
        "Could a scientist create a new species?",
        "Are you afraid of what you might create?",
        "Does the creature have to be beautiful?",
        "Isn't that unnatural?",
        "Why are you so interested in life?",
        "What would you do next if you succeeded?",
    ],
    "literature_to_science": [
        "What kind of books do you enjoy?",
        "Could you recommend a novel?",
        "Why Hoffmann?",
        "Do you believe in ghosts?",
        "Can fiction tell us the truth?",
        "What makes a bad novel?",
        "Would you ever write a novel?",
        "Can novels help a scientist?",
        "Do you publish your results?",
        "Do you welcome criticism?",
        "Why repeat an experiment?",
        "Can accidents lead to discoveries?",
        "Do you keep a notebook?",
        "Does science require patience?",
        "Is laboratory work boring?",
        "How do you unwind after work?",
        "How is a play like an experiment?",
        "Do you prefer working alone?",
        "What makes a good colleague?",
        "What do you value in a friend?",
    ],
}

class ExtendedConversation(unittest.TestCase):
    def test_explicit_statement_does_not_need_prior_topic(self):
        for prompt, key in (
            ("The journey was quite tiring.", "journey_bad"),
            ("I play the violin.", "play_instrument"),
            ("I sell rare books.", "shop"),
        ):
            self.assertEqual(key, choose(prompt, None, set())[0])
        self.assertIsNone(choose("Not particularly.", None, set()))
        self.assertIsNone(choose("Do you take sugar?", "gin", set()))

    def test_authored_bridges(self):
        for prompt, old, new in (
            ("Can novels help a scientist?", "books", "science"),
            ("How do you unwind after work?", "science", "theatre"),
            ("How is a play like an experiment?", "theatre", "science"),
            ("Do you prefer working alone?", "science", "company"),
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(new, choose(prompt, old, set())[1])

    def test_extended_replay(self):
        for name, prompts in VISITS.items():
            results = {}
            for label, cls in (("baseline", UnifiedConversationVisit),
                               ("candidate", ConversationAccessVisit)):
                visit = cls(Individual(), name)
                repairs = 0
                longest = streak = 0
                for index, prompt in enumerate(prompts, 1):
                    reply, trace = visit.turn(prompt)
                    self.assertEqual(trace["calls"], 0)
                    self.assertEqual(len(visit.history), index)
                    self.assertEqual(visit.history[-1], (prompt, reply))
                    if trace["route"] == "repair":
                        repairs += 1
                        streak = 0
                    else:
                        streak += 1
                        longest = max(longest, streak)
                    print("EXTENDED TURN", name, label, index, trace["route"], repr(prompt), repr(reply))
                results[label] = repairs
                print("EXTENDED RESULT", name, label, "repairs", repairs, "/", len(prompts), "longest nonrepair", longest)
            self.assertLess(results["candidate"], results["baseline"])

if __name__ == "__main__":
    unittest.main()
