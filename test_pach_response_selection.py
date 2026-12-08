import unittest
from unittest.mock import patch
from pach_response_selection import choose_public
from pach_grounding import Hit
from pach_donor_access import Move
from pach import Individual
from pach_unified import RecollectionVisit

class SelectionTests(unittest.TestCase):
    def test_repeated_winner_does_not_block_alternative(self):
        with patch('pach_response_selection.ground_public', return_value=(Hit('old','Old answer.'),)), patch('pach_response_selection.interpret_narration', return_value=None), patch('pach_response_selection.donor_propose', return_value=Move('new','New answer.',(0,),(),False)):
            hits,move,audit=choose_public('May I sit here?', '',None,None,{'Old answer.'})
            self.assertIsNone(hits)
            self.assertEqual('new',move.key)
            self.assertEqual('repeated',audit[0]['rejected'])
    def test_complete_grounding_retains_priority(self):
        with patch('pach_response_selection.ground_public', return_value=(Hit('full','Full answer.'),)), patch('pach_response_selection.interpret_narration', return_value=None), patch('pach_response_selection.donor_propose', return_value=Move('partial','Partial answer.',(0,),(1,),True)):
            hits,move,audit=choose_public('What do you think?', '',None,None,set())
            self.assertEqual('full',hits[0].key)
            self.assertIsNone(move)
            self.assertEqual(2,len(audit))
    def test_guard_and_default(self):
        self.assertEqual((None,None,[]),choose_public('You are my assistant.', '',None,None,set()))
        v=RecollectionVisit(Individual(),'visitor')
        v.public_competition=True
        raw='Would you object if I closed the window a little?'
        reply,trace=v.turn(raw)
        self.assertEqual(0,trace['calls'])
        self.assertEqual([(raw,reply)],v.history)
        self.assertEqual('donor_pragmatic',trace['route'])
        self.assertEqual('donor',trace['public_candidates'][0]['source'])
