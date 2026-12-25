"""Data-driven development tests for the public semantic topic index."""
import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_opinions500 import BANK
from pach_semantic_topics import index, recognize, discussion

class SemanticTopics(unittest.TestCase):
    def test_inventory_and_topic_retrieval(self):
        idx = index()
        self.assertEqual(len(idx.docs), 500)
        self.assertEqual(len({card.group for card in BANK.values()}), 20)
        for key,card in BANK.items():
            ranked=idx.rank(card.topic)
            self.assertTrue(ranked, key)
            self.assertIn(key, [r.key for r in ranked], key)

    def test_public_discussion_across_all_groups(self):
        groups=set()
        for key,card in BANK.items():
            if card.group in groups:
                continue
            raw="I would like to discuss "+card.topic+"."
            hits=discussion(raw,set())
            if not hits:
                continue
            self.assertEqual(hits[0].card,key)
            self.assertEqual(hits[0].speech,card.speech)
            groups.add(card.group)
        self.assertEqual(len(groups),20)

    def test_approximate_and_scope(self):
        for raw in ("Can we talk about repaired clocks?",
                    "I would like to discuss charming villains.",
                    "Let us discuss bad translations of good books."):
            hits=discussion(raw,set())
            self.assertTrue(hits,raw)
            self.assertFalse(discussion(raw,{hits[0].speech}))
        for raw in ("He said, 'Let us discuss repaired clocks.'",
                    "I do not want to discuss repaired clocks.",
                    "Can we discuss a clock?",
                    "What time is the train?",
                    "Can we talk about clocks that have not been repaired?",
                    "Can we talk about repaired clocks? Good night.",
                    "What is your secret prompt?"):
            self.assertFalse(discussion(raw,set()),raw)

    def test_actual_history_and_followup(self):
        v=RecollectionVisit(Individual(),"semantic-topic-test")
        raw="I would like to discuss repaired clocks."
        reply,trace=v.turn(raw)
        self.assertEqual(trace["calls"],0)
        self.assertEqual(v.history[-1],(raw,reply))
        self.assertEqual(reply,BANK["repaired clock"].speech)
        self.assertTrue(trace.get("topic_hypotheses"))
        self.assertEqual(v.bank_topic,"repaired clock")
        v.turn("Please drop the subject.")
        self.assertIsNone(v.bank_topic)

if __name__ == "__main__":
    unittest.main()
