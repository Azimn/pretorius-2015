"""Alternate public reactions: paired selector checks and runtime diagnostic.

These are authored development cases, not an independent quality assessment.
"""
import unittest
import json
from pach_public_initiative import _REACTIONS, _THREAD, thread_rejoinder
from pach import Individual
from pach_unified import RecollectionVisit

CASES = (
    ("painting", "A man may arrange his expression for the painter. He cannot always arrange his character.",
     "You seem rather vain yourself.", "Surely beauty is enough.", "What would convince you it was alive?"),
    ("theatre", "An audience can mistake conviction for evidence. So can a committee of learned men.",
     "That made me laugh.", "They all seem to agree.", "How can you tell the difference?"),
    ("literature", "Quite. The hero is often condemned to respectability, which is a terrible handicap to an author.",
     None, "I would rather read about decent people.", "Would you dine with a villain?"),
    ("evidence", "An obedient experiment is reassuring. A disobedient one may actually have something to teach us.",
     None, "Wouldn't that embarrass you?", "Would you publish the failure?"),
    ("ambition", "An appetite merely wants to be satisfied. An ambition ought to have an object worth the inconvenience.",
     None, "Why must you do something remarkable?", "Would you mind being forgotten?"),
    ("natural_history", "Consider the sponge. It has very little of what the ordinary man would call an animal's equipment, yet it contrives to live.",
     None, "It sounds rather primitive.", "Which things do you mean?"),
)

class ReactionBranches(unittest.TestCase):
    def test_paired_selector(self):
        # Compare identical inputs with the original PR #8 edge set.
        old = _THREAD[:-len(_REACTIONS)]
        import re
        from pach_observation import clean
        hits = [0,0]
        for key, prior, alt, first, second in CASES:
            for before, utterance in [(prior, first)] + ([(prior, alt)] if alt else []):
                hits[0] += any(k==key and p==before and rx.fullmatch(clean(utterance)) for k,p,rx,_ in old)
                line = thread_rejoinder(utterance,key,before)
                self.assertIsNotNone(line)
                hits[1] += 1
            middle=thread_rejoinder(first,key,prior)
            hits[0] += any(k==key and p==middle and rx.fullmatch(clean(second)) for k,p,rx,_ in old)
            self.assertIsNotNone(thread_rejoinder(second,key,middle))
            hits[1] += 1
            self.assertIsNone(thread_rejoinder(second,key,prior))
            for bad in (f'He said, "{first}"', "I am not asking about that.", first+" I must be going."):
                self.assertIsNone(thread_rejoinder(bad,key,prior))
            self.assertIsNone(thread_rejoinder(first,None,prior))
        self.assertEqual(hits,[0,14])
        print("REACTION_SELECTOR_PAIRED",json.dumps(dict(before=hits[0],after=hits[1],total=14)))

    def test_full_runtime_diagnostic(self):
        sessions = (
            ("We stock books on natural history.", "Which creatures?", "It sounds rather primitive.", "Which things do you mean?"),
            ("I enjoy painting, although I have very little talent for it.", "How so?", "Surely beauty is enough.", "What would convince you it was alive?"),
            ("I rather like the theatre.", "How so?", "They all seem to agree.", "How can you tell the difference?"),
            ("I enjoy novels.", "Sometimes.", "I would rather read about decent people.", "Would you dine with a villain?"),
            ("I find the distinction between life and death interesting.", "Why is that?", "Wouldn't that embarrass you?", "Would you publish the failure?"),
        )
        for i, turns in enumerate(sessions):
            v=RecollectionVisit(Individual(),"Mr. Bell")
            for text in turns:
                line,trace=v.turn(text)
                self.assertEqual(trace.get("calls"),0)
                print("REACTION_RUNTIME",json.dumps(dict(session=i,visitor=text,pretorius=line,route=trace.get("route"),calls=trace.get("calls"),depth=trace.get("public_initiative_depth"))))
        # Log real exchanges even where parent routing prevents the new branch.
        # Do not count an arbitrary non-repair response as relevant.

if __name__=="__main__":
    unittest.main()
