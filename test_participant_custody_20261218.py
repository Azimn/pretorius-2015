"""Participant custody regression for the actual offline candidate.
Development fixtures, not independent conversational quality evidence.
Source: pach.py and PR 39 at 9a860d353c5c5bc3fd2ccfe12113f49d12e7676c.
MINIMUS seam: participant ID, admitted report ID, spoken reply and retrieval trace.
"""
import json
import unittest
from pach import Individual
from pach_unified import RecollectionVisit


class ParticipantCustody(unittest.TestCase):
    def test_interleaved_correction_and_return(self):
        brain = Individual()
        henry = RecollectionVisit(brain, "Henry")
        elizabeth = RecollectionVisit(brain, "Elizabeth")

        def turn(visit, text):
            reply, trace = visit.turn(text)
            print("PARTICIPANT_CUSTODY " + json.dumps({
                "participant": visit.visitor, "input": text,
                "spoken": reply, "trace": trace}), flush=True)
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(visit.history[-1], (text, reply))
            return reply, trace

        turn(henry, "I borrowed an atlas.")
        turn(elizabeth, "I borrowed a compass.")
        original = brain.visitor_reports["Elizabeth"]
        turn(henry, "Actually, I borrowed a telescope.")
        corrected = brain.visitor_reports["Henry"]
        self.assertEqual(corrected.item, "a telescope")
        self.assertEqual(brain.visitor_reports["Elizabeth"], original)
        for visit, report, forbidden in (
            (RecollectionVisit(brain, "Henry"), corrected, "compass"),
            (RecollectionVisit(brain, "Elizabeth"), original, "telescope"),
        ):
            reply, trace = turn(visit, "What did I borrow?")
            self.assertIn(report.item, reply)
            self.assertNotIn(forbidden, reply)
            self.assertIn(report.id, trace["retrieved"])
        stranger = RecollectionVisit(brain, "Stranger")
        reply, trace = turn(stranger, "What did I borrow?")
        self.assertNotIn("telescope", reply)
        self.assertNotIn("compass", reply)
        self.assertNotIn(corrected.id, trace["retrieved"])
        self.assertNotIn(original.id, trace["retrieved"])
        for text in ("I never borrowed a violin.",
                     'Henry said, "I borrowed a violin."',
                     "Elizabeth borrowed a violin."):
            turn(henry, text)
            self.assertEqual(brain.visitor_reports["Henry"], corrected)
            self.assertEqual(brain.visitor_reports["Elizabeth"], original)


if __name__ == "__main__":
    unittest.main()
