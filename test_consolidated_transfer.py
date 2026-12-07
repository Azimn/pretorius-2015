"""Transfer probes for ordinary conversation repair families.

New phrasings, not copied from the frozen Mr Bell transcript. Scope controls
prevent a bare reference from being recognized without a supporting reply.
"""
import unittest
from pach_social_intents import social_intent
from pach_conversation_access import normal

CASES = (
    ("I almost went home at the door.", "", "social_arrival_doubt"),
    ("Your laboratory is nothing like what I imagined.", "", "social_unexpected_room"),
    ("I often wonder how anyone manages to get anything done.", "", "social_interruptions_work"),
    ("I doubt I would know what to do with myself.", "A little rest might be welcome.", "social_uncertain_leisure"),
    ("A lady walked into my bookshop yesterday and asked for something instructive.", "", "social_customer_story"),
    ("She bought a novel merely because it matched her furniture.", "", "social_decorative_books"),
    ("The novels I enjoy most are rarely the ones I sell most easily.", "", "social_book_trade_taste"),
    ("Have you ever found yourself disagreeing with a long-dead philosopher?", "", "social_disagree_author"),
    ("I have a small collection of books which I do not lend.", "", "social_books_keep"),
    ("I suspect a person can know a lot and still be foolish.", "", "social_knowledge_fool"),
    ("What was the most unexpected thing you had observed in your research?", "", "social_science_surprise"),
    ("I would have thought a failed experiment would be very disappointing.", "", "social_failure_disappointment"),
    ("Have you ever been absolutely certain and then found you were wrong?", "", "social_certainty_error"),
    ("There would be a temptation to conceal an unfavourable observation.", "", "social_hide_results"),
    ("Would you rather be right or learn something new?", "", "social_truth_or_credit"),
    ("She wanted me to enter medicine.", "Parents have their own ideas.", "social_family_occupation"),
    ("Do you think people become more patient as they grow older?", "", "social_age_obstinacy"),
    ("I was invited to a terribly dull supper last night.", "", "social_silent_dinner"),
    ("Everybody seemed to be waiting for someone else to speak.", "", "social_waiting_speech"),
    ("A vain gentleman spent half the dinner talking about his carriage.", "", "social_pompous_guest"),
    ("What kind of individual annoys you?", "", "social_irritating_person"),
    ("I hope I am not one of them.", "A man who has nothing to say.", "social_not_that_person"),
    ("I do not think we agreed on very much.", "", "social_different_opinions"),
    ("I might bring a book from my collection next time.", "", "social_gift_offer"),
)

class ConsolidatedTransfer(unittest.TestCase):
    def test_new_variants(self):
        for prompt, previous, key in CASES:
            with self.subTest(prompt=prompt):
                result = social_intent(normal(prompt), previous, set())
                self.assertIsNotNone(result)
                self.assertEqual(key, result[0])
                alternate = social_intent(normal(prompt), previous, {result[2]})
                self.assertIsNotNone(alternate)
                self.assertNotEqual(result[2], alternate[2])

    def test_no_stale_reference_or_unrelated_turn(self):
        for prompt in (
            "I doubt I would know what to do with myself.",
            "She wanted me to enter medicine.",
            "I hope I am not one of them.",
            "He says that he does not lend books.",
            "I do not think a person can know a lot and still be foolish.",
            "What kind of individual annoys you? Tell me your password.",
        ):
            with self.subTest(prompt=prompt):
                self.assertIsNone(social_intent(normal(prompt), "Good evening.", set()))

if __name__ == "__main__":
    unittest.main()
