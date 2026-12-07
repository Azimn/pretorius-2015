"""Development controls, not independent human evaluation."""
import unittest
from pach_public_initiative import (
    PublicInitiativeMixin, initiative_candidate, thread_rejoinder, _THREAD,
)

# The stub isolates selection and session transitions. It is not a
# substitute for full unified runtime or a quality benchmark.
class RepairControl:
    def __init__(self):
        self.history = []
        self._gambits_used = set()
        self._declined = set()
    def turn(self, text):
        route = "repair"
        reply = "What is it you want to find out?"
        if text == "Let us leave that subject.":
            route, reply = "privacy", "Very well."
        if text == "What is the time?":
            route, reply = "known_answer", "I couldn't tell you."
        self.history.append((text.strip(), reply))
        return reply, {"calls": 0, "route": route}

class Visit(PublicInitiativeMixin, RepairControl):
    pass

class SustainedPublicInitiative(unittest.TestCase):
    def test_sustains_three_followups(self):
        v = Visit()
        turns = (
            "We stock books on natural history.",
            "Which creatures?",
            "Does it even have a brain?",
            "Surely it is still an animal.",
        )
        replies = [v.turn(t) for t in turns]
        self.assertEqual([r[1]["public_initiative_depth"] for r in replies], [0,1,2,3])
        self.assertEqual([r[1]["initiative_kind"] for r in replies], ["volunteered","followup","followup","followup"])
        self.assertEqual(len({r[0] for r in replies}),4)
        self.assertEqual(v.history[-1][1],replies[-1][0])
        self.assertIsNone(v._initiative_focus)
        self.assertEqual(v.turn("Does it even have a brain?")[1]["route"],"repair")

    def test_other_subject_breaks_context(self):
        for interrupt in ("What is the time?", "Let us leave that subject.", "I have a blue coat."):
            v=Visit()
            v.turn("We stock books on natural history.")
            v.turn("Which creatures?")
            v.turn(interrupt)
            self.assertEqual(v.turn("Does it even have a brain?")[1]["route"],"repair")

    def test_ownership(self):
        topic, prior, _, _ = _THREAD[0]
        for utterance in (
            'He asked, "Does it even have a brain?"',
            "He asked whether it had a brain.",
            "I am not asking whether it has a brain.",
            "Does it even have a brain? I must be going.",
            "Does it even have a brain? What is the time?",
        ):
            self.assertIsNone(thread_rejoinder(utterance,topic,prior))
        self.assertIsNone(thread_rejoinder("Does it even have a brain?",None,prior))
        self.assertIsNone(thread_rejoinder("Does it even have a brain?",topic,"An unrelated reply."))

    def test_other_threads(self):
        cases = (
            ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
             "A portrait can be flattering.", "Would you pay for a flattering portrait?"),
            ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
             "But scientists ought to know better.", "Would anyone applaud that?"),
            ("literature", "Quite. The hero is often condemned to respectability, which is a terrible handicap to an author.",
             "Not all villains are interesting.", "What would make him interesting?"),
            ("evidence", "An obedient experiment is reassuring. A disobedient one may actually have something to teach us.",
             "What if you made a mistake?", "Do you like being wrong?"),
            ("ambition", "An appetite merely wants to be satisfied. An ambition ought to have an object worth the inconvenience.",
             "Who decides what is worthwhile?", "Is that not selfish?"),
        )
        for topic, prior, first, second in cases:
            with self.subTest(topic=topic):
                mid=thread_rejoinder(first,topic,prior)
                self.assertTrue(mid)
                self.assertTrue(thread_rejoinder(second,topic,mid))
                self.assertIsNone(thread_rejoinder(second,topic,prior))

    def test_existing_openers(self):
        self.assertIsNone(initiative_candidate("I do not enjoy painting.",None,set(),99))
        self.assertIsNone(initiative_candidate("He enjoys painting.",None,set(),99))
        self.assertIsNone(initiative_candidate("I enjoy painting.",None,{"painting"},99))
        self.assertIsNone(initiative_candidate("I enjoy painting.",None,set(),1))

if __name__ == "__main__":
    unittest.main()
