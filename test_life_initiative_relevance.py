"""Development regressions for a previously observed subject mismatch."""
import unittest
import json
from pach_public_initiative import initiative_candidate, thread_rejoinder
from test_sustained_public_initiative import Visit
from pach import Individual
from pach_unified import RecollectionVisit

OPENERS = (
    "I find the distinction between life and death interesting.",
    "I'm particularly interested in what makes something alive.",
    "I often wonder what makes a thing alive.",
)

class LifeInitiativeRelevance(unittest.TestCase):
    def test_recognition_and_reuse(self):
        for visitor in OPENERS:
            key, line, follow = initiative_candidate(visitor, None, set(), 99)
            self.assertEqual(key, "life")
            self.assertFalse(follow)
            self.assertIn("animation", line)
            self.assertIsNone(initiative_candidate(visitor, None, {"life"}, 99))
        self.assertEqual(initiative_candidate("Why?", "evidence", set(), 99)[0], "evidence")

    def test_ownership_and_restraint(self):
        for visitor in (
            "I do not find the distinction between life and death interesting.",
            "My brother finds the distinction between life and death interesting.",
            'He said, "I find the distinction between life and death interesting."',
            "I lost my father yesterday.",
            "I find the distinction between life and death interesting. I'd rather not discuss it.",
            "I am interested in what makes something alive, but not today.",
        ):
            self.assertIsNone(initiative_candidate(visitor, None, set(), 99), visitor)

    def test_sustained_selector_path(self):
        for opener in OPENERS:
            v = Visit()
            lines = []
            for visitor in (opener, "How so?", "A machine can move too.", "What would you look for?"):
                line, trace = v.turn(visitor)
                lines.append(line)
                self.assertEqual(trace.get("calls"), 0)
                self.assertIn(trace["route"], {"authored_initiative", "initiative_rejoinder"})
                self.assertEqual(v.history[-1], (visitor, line))
            self.assertEqual(len(set(lines)), 4)
            self.assertIn("sustains its own activity", lines[-1])
            self.assertIsNone(v._initiative_focus)
            self.assertIsNone(thread_rejoinder("A machine can move too.", "life", "A different subject."))

    def test_refusal_after_last_rejoinder(self):
        for factory in (Visit, lambda: RecollectionVisit(Individual(), "visitor")):
            v = factory()
            for visitor in (OPENERS[0], "How so?", "A machine can move too.", "What would you look for?"):
                v.turn(visitor)
            line, trace = v.turn("I'd rather not discuss it.")
            self.assertEqual(trace.get("calls"), 0)
            self.assertNotEqual(trace.get("route"), "repair")
            self.assertFalse(line.endswith("?"), line)
            self.assertIsNone(v._initiative_focus)
            self.assertIn("life", v._declined)
            self.assertIsNone(initiative_candidate(OPENERS[0], None, v._declined, 99))

    def test_refusal_during_open_thread(self):
        v=Visit()
        v.turn(OPENERS[0])
        line, trace=v.turn("I'd rather not discuss that.")
        self.assertEqual(trace["route"], "initiative_release")
        self.assertIn("life", v._declined)
        self.assertFalse(line.endswith("?"))

    def test_native_runtime_diagnostic(self):
        # Full candidate may take a stronger established route. Log speech
        # rather than claiming selector matches are conversational quality.
        v = RecollectionVisit(Individual(), "visitor")
        for visitor in (OPENERS[0], "How so?", "A machine can move too.", "What would you look for?", "I'd rather not discuss it.", "Good night."):
            line, trace = v.turn(visitor)
            self.assertEqual(trace.get("calls"), 0)
            print("LIFE_INITIATIVE_RUNTIME", json.dumps(dict(visitor=visitor, reply=line, route=trace.get("route"), calls=trace.get("calls"), initiative=trace.get("initiative_kind"))))

if __name__ == "__main__":
    unittest.main()
