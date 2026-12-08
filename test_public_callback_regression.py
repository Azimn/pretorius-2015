"""Public initiative development regressions, not human validation."""
import unittest
from pach_public_initiative import public_callback, _CALLBACKS
from pach_unified import RecollectionVisit
from pach import Individual

class PublicCallbackRegression(unittest.TestCase):
    def test_callback_requires_actual_earlier_speech(self):
        prompts = (
            "Can scientific instruments deceive us?",
            "Does popularity prove anything?",
            "Does every animal need nerves?",
        )
        for (key, prior, _, line), prompt in zip(_CALLBACKS, prompts):
            with self.subTest(key=key):
                history = [("earlier remark", prior), ("a", "other"),
                           ("b", "different"), (prompt, "repair")]
                self.assertEqual(public_callback(prompt, history, set()), (key,line))
                self.assertIsNone(public_callback(prompt, history[1:], set()))
                self.assertIsNone(public_callback(prompt, history, {key}))
                self.assertIsNone(public_callback(prompt, [("a","other"),("b","different"),("c",prior),(prompt,"repair")], set()))
                self.assertIsNone(public_callback(prompt, [("a",prior),("b",line),("c","different"),(prompt,"repair")], set()))
                self.assertIsNone(public_callback('He asked, "'+prompt+'"', history, set()))
                self.assertIsNone(public_callback(prompt+" I must go.", history, set()))
                self.assertIsNone(public_callback("I am not asking about that.", history, set()))

    def test_theatre_no_echo(self):
        v = RecollectionVisit(Individual(), "Mr. Bell")
        line, trace = v.turn("I rather like the theatre.")
        self.assertEqual(trace.get("calls"),0)
        self.assertEqual(trace.get("initiative_kind"),"volunteered")
        self.assertEqual(line.casefold().count("a good performance"),1)
        self.assertTrue(line.startswith("I do too."))
        follow, trace = v.turn("How so?")
        self.assertEqual(trace.get("calls"),0)
        self.assertIn("committee",follow)

if __name__ == "__main__":
    unittest.main()
