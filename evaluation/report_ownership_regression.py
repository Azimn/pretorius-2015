"""Native PACH report ownership regression, no model calls.
Run from checkout: PYTHONPATH=. python evaluation/report_ownership_regression.py
Source: pach.py and participant roadmap dbfaae08a12b159c49f680c6c313141a8e122552.
Synthetic controls, not a live interview. MINIMUS Expression handoff:
preserve canonical owner, report provenance and correction isolation.
RiveScript 1.15.0 sessions module (MIT), conceptual comparison only:
https://rivescript.readthedocs.io/en/latest/_modules/rivescript/sessions.html
Upstream execution blocked: module unavailable; local GitHub DNS failure.
"""
import unittest
from pach import Individual, Visit

class Ownership(unittest.TestCase):
    def test_correction_isolation(self):
        brain = Individual()
        henry = Visit(brain, 'henry', 'hybrid-offline')
        elizabeth = Visit(brain, 'elizabeth', 'hybrid-offline')
        self.assertIsNotNone(henry._remember('I borrowed a microscope.', 1))
        self.assertIsNotNone(elizabeth._remember('I borrowed a book.', 1))
        self.assertIsNotNone(henry._remember('Actually, I borrowed a lens.', 2))
        self.assertEqual(brain.visitor_reports['henry'].item, 'a lens')
        self.assertEqual(brain.visitor_reports['elizabeth'].item, 'a book')
        for text in ('Henry borrowed a telescope.', 'I never borrowed a telescope.', '"I borrowed a telescope."', 'I borrowed a lens and a telescope.'):
            self.assertIsNone(henry._remember(text, 3), text)
        self.assertEqual(brain.visitor_reports['henry'].item, 'a lens')
        Visit(brain, 'henry', 'hybrid-offline')
        self.assertEqual(brain.visitor_reports['henry'].item, 'a lens')
        self.assertNotIn('stranger', brain.visitor_reports)

if __name__ == '__main__': unittest.main(verbosity=2)
