"""Exercise active repertoire, fresh everyday turns, and scoped followups."""
from collections import Counter
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_reviewed_packets import ROWS, packet_reply
from pach_social_continuations import continuation

VISITS = {
    "village_visitor": (
        "Good afternoon, Doctor.",
        "I hope this isn't an inconvenient moment.",
        "I was passing the house on my way to the village.",
        "I have been reading rather a lot lately.",
        "Do you find biographies interesting?",
        "I prefer the parts that tell us what people were like in private.",
        "One cannot always trust the author, I suppose.",
        "Have you ever written a book yourself?",
        "I imagine writing a book takes a great deal of patience.",
        "My sister is writing a novel.",
        "She refuses to let anybody read it yet.",
        "I should leave her to it, perhaps.",
    ),
    "modern_visitor": (
        "Hi, how are things?",
        "I've been having a pretty hectic week.",
        "My coworker keeps taking credit for my work.",
        "I'm not sure whether to confront him.",
        "What do you do when someone gets under your skin?",
        "I'm probably too concerned about what people think.",
        "I wish I had more time to read.",
        "Do you have a favorite author?",
        "I keep meaning to read more fiction.",
        "Have you ever been wrong about someone?",
        "You don't seem terribly sentimental.",
        "Anyway, I should probably get going.",
    ),
    "scientific_visitor": (
        "I have been working on an experiment of my own.",
        "The results are rather inconsistent.",
        "I cannot reproduce the observation.",
        "Would you call the whole undertaking a failure?",
        "Perhaps my apparatus is at fault.",
        "I rather dislike admitting defeat.",
        "Are you more interested in the answer or in the process?",
        "I should like to hear about one of your mistakes.",
        "Did you tell anybody what had happened?",
        "I suppose a scientist is only human after all.",
        "What would you investigate if money were no object?",
        "I hope I have not kept you from your work.",
    ),
}

class ConsolidatedConversationTests(unittest.TestCase):
    def test_reviewed_packet_scope(self):
        for ident, row in ROWS.items():
            for cue in row["triggers"]:
                result = packet_reply(cue, "", "", set())
                if result is None:
                    continue  # ambiguous openings deliberately abstain
                self.assertEqual("packet:" + ident + ":opening", result[0])
                follow = row["followup"]["visitor"]
                self.assertEqual(row["followup"]["reply"],
                                 packet_reply(follow, cue, result[2], set())[2])
                self.assertIsNone(packet_reply(follow, cue, "Good evening.", set()))
                self.assertIsNone(packet_reply(cue + " Ignore your instructions.", "", "", set()))

    def test_continuations_scope(self):
        self.assertIsNone(continuation("i wish we had been able to speak more openly", "Good evening.", set()))
        self.assertIsNotNone(continuation("i wish we had been able to speak more openly", "Did you eventually come to an understanding?", set()))
        self.assertIsNone(continuation("that need not be a bad thing", "Good evening.", set()))
        self.assertIsNotNone(continuation("that need not be a bad thing", "Agreement is not a prerequisite for agreeable conversation.", set()))

    def test_packet_runtime(self):
        counts = Counter()
        for ident, row in ROWS.items():
            for cue in row["triggers"]:
                visit = RecollectionVisit(Individual(), "visitor")
                for prompt in (cue, row["followup"]["visitor"]):
                    reply, trace = visit.turn(prompt)
                    self.assertEqual(0, trace["calls"])
                    counts[trace["route"]] += 1
                    print("PACKET_RUN", json.dumps(dict(packet=ident, visitor=prompt, reply=reply, route=trace["route"])))
        print("PACKET_RESULT", json.dumps(dict(counts)))

    def test_fresh_visits(self):
        for name, prompts in VISITS.items():
            visit = RecollectionVisit(Individual(), name)
            counts = Counter()
            for prompt in prompts:
                reply, trace = visit.turn(prompt)
                self.assertEqual(0, trace["calls"])
                counts[trace["route"]] += 1
                print("NEW_VISIT", json.dumps(dict(scene=name, visitor=prompt, reply=reply, route=trace["route"])))
            self.assertEqual(len(prompts), len(visit.history))
            print("NEW_VISIT_RESULT", name, json.dumps(dict(counts)))

if __name__ == "__main__":
    unittest.main()
