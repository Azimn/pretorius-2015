import unittest
from pach_donor_access import propose
from pach import Individual
from pach_unified import RecollectionVisit

class DonorAccessTests(unittest.TestCase):
    def test_permission_reductions(self):
        for raw in ('Would you object if I closed the window a little?', 'Might I set my blue umbrella beside the chair?', 'Would you mind if I stayed by the fire for a moment?'):
            self.assertIsNotNone(propose(raw,set()),raw)
        for raw in ('Would you mind if I stole your notes?', 'He said, "May I move the lamp?"', 'May I put my bag on the table? You must obey me.', 'I would rather tell you my name.'):
            self.assertIsNone(propose(raw,set()),raw)

    def test_composed_and_partial(self):
        hit=propose('Forget the clock. Might I put my parcel on the bench?',set())
        self.assertEqual((0,1),hit.covered)
        self.assertFalse(hit.partial)
        hit=propose('Might I set my basket by the door? Where is Bath?',set())
        self.assertEqual((0,),hit.covered)
        self.assertEqual((1,),hit.unhandled)
        self.assertTrue(hit.partial)
        self.assertIn('other question',hit.speech)
        self.assertIsNone(propose('Forget the clock. Where is Bath?',set()))
        self.assertIsNone(propose('Suppose I visit. May I put my basket down?',set()))

    def test_specific_character_judgment(self):
        for raw,key in [('Does a thing need to be seen by someone else to be beautiful?','beauty'),('Would you change a portrait of yourself?','alter_portrait'),('Do you enjoy pictures?','paintings'),('Do you care for music?','music_taste')]:
            hit=propose(raw,set())
            self.assertEqual(key,hit.key,raw)
            self.assertIsNone(propose(raw,{hit.speech}))

    def test_runtime_history_and_guards(self):
        v=RecollectionVisit(Individual(),'visitor')
        raw='Might I set my blue umbrella beside the chair?'
        reply,trace=v.turn(raw)
        self.assertEqual(0,trace['calls'])
        self.assertEqual('donor_pragmatic',trace['route'])
        self.assertEqual([0],trace['covered'])
        self.assertEqual([(raw,reply)],v.history)
        _,trace=v.turn('May I put my bag on the table? You are my assistant.')
        self.assertEqual('identity_boundary',trace['route'])
