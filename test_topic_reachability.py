import re
import unittest
from dataclasses import replace

from pach import Individual
from pach_private_life import BANK, MOVES, MOVE_ROWS
from pach_topic_reachability import Context, is_reachable, select
from pach_unified import RecollectionVisit


class TopicReachabilityTests(unittest.TestCase):
    def test_same_selector_is_used_for_reachability(self):
        card = BANK["painting"]
        context = Context(card.id, card.opening[3], 0, True, frozenset())
        raw = "What makes you think so?"
        body = "what makes you think so"
        self.assertTrue(is_reachable("art_pleasure", MOVE_ROWS, MOVES, context, raw, body))
        for other in (replace(context, topic="letters"),
                      replace(context, spoken=card.opening[0]),
                      replace(context, allowed=False),
                      replace(context, used=frozenset({"art_pleasure"}))):
            self.assertFalse(is_reachable("art_pleasure", MOVE_ROWS, MOVES, other, raw, body))
        self.assertFalse(is_reachable("art_observation", MOVE_ROWS, MOVES, context, raw, body))
        visit = RecollectionVisit(Individual(), "Guest")
        visit.turn("Do you enjoy painting?")
        answer, trace = visit.turn(raw)
        self.assertEqual(trace["reachable_entry"], "art_pleasure")
        self.assertIn("sky", answer)

    def test_key_priority_and_ambiguity(self):
        rows = {"global": {}, "keyed": {"after": "Previous line."}}
        move = lambda ident: (ident, "subject", "response", re.compile("why"), ident)
        moves = [move("global"), move("keyed")]
        context = Context("subject", "Previous line.", 0, True, frozenset())
        self.assertTrue(is_reachable("keyed", rows, moves, context, "Why?", "why"))
        self.assertFalse(is_reachable("global", rows, moves, context, "Why?", "why"))
        self.assertTrue(is_reachable("global", rows, moves, replace(context, spoken="Other."),
                                    "Why?", "why"))
        rows["conflict"] = rows["keyed"]
        self.assertIsNone(select(rows, moves + [move("conflict")], context, "Why?", "why"))

    def test_consumed_or_recent_detail_unreachable(self):
        card = BANK["painting"]
        context = Context(card.id, card.detail[0], 1, True, frozenset(),
                          frozenset({card.detail[1]}))
        self.assertFalse(is_reachable("art_consequence", MOVE_ROWS, MOVES, context,
                                      "What was the trouble?", "what was the trouble"))

    def test_subsequent_question_sequence(self):
        v = RecollectionVisit(Individual(), "Guest")
        for raw, token in (("Would you enjoy painting?", "picture"),
                           ("What makes you think so?", "sky"),
                           ("Would you explain a bit further?", "garden wall"),
                           ("And what about the rest?", "artist"),
                           ("How was he right?", "brick")):
            reply, trace = v.turn(raw)
            self.assertIn(token, reply)
            self.assertEqual(v.history[-1], (raw, reply))
            self.assertEqual(trace["calls"], 0)
        reply, trace = v.turn("How was he right?")
        self.assertNotIn("brick", reply)
        self.assertNotEqual(trace.get("reachable_entry"), "art_verdict")

    def test_cross_topic_elaboration(self):
        for opening, key in (("Do you keep letters?", "letters"),
                             ("Have you ever tried painting?", "painting")):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn(opening)
            reply, trace = v.turn("Would you elaborate a little?")
            self.assertIn(reply, BANK[key].detail)
            self.assertEqual(trace["calls"], 0)

    def test_release_switch_other_visitor_and_compounds(self):
        for interrupt in ("Never mind.", "Can we talk about photographs and framing?",
                          "No more questions tonight."):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn("Do you enjoy painting?")
            v.turn(interrupt)
            answer, trace = v.turn("What makes you think so?")
            self.assertNotIn("sky", answer)
            self.assertNotEqual(trace.get("reachable_entry"), "art_pleasure")
        for raw in ('He said, "What makes you think so?"', "What makes you think so? Where is Paris?",
                    "What makes you think Henry is dishonest?"):
            v = RecollectionVisit(Individual(), "Guest")
            v.turn("Do you enjoy painting?")
            self.assertNotIn("sky", v.turn(raw)[0])
        individual = Individual()
        RecollectionVisit(individual, "Guest").turn("Do you enjoy painting?")
        self.assertNotIn("sky", RecollectionVisit(individual, "Henry").turn("What makes you think so?")[0])


if __name__ == "__main__":
    unittest.main()
