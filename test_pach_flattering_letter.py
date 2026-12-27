import unittest
from pach import Individual
from pach_flattering_letter import FlatteringLetterVisit
from pach_overdue_loan import OverdueLoanVisit
OPEN="I received a flattering letter today. The writer wants a favour."
REQUEST="He wants a recommendation."
KNOW="I know his work only slightly."
QUESTION="Would you take the compliment seriously?"
CLOSE="I may write a short reply."

class LetterTests(unittest.TestCase):
    def setUp(self):
        self.v=FlatteringLetterVisit(Individual(),"visitor")

    def check(self,text,kind):
        reply,trace=self.v.turn(text)
        self.assertEqual(trace['route'],'flattering_letter')
        self.assertEqual(trace['answer_kind'],kind)
        self.assertFalse(trace['verified_fact'])
        self.assertFalse(trace['commitment_created'])
        self.assertEqual(trace['calls'],0)
        return reply

    def test_chain(self):
        self.check(OPEN,'opening')
        self.check(REQUEST,'request')
        self.check(KNOW,'knowledge')
        self.check(QUESTION,'judgment')
        self.check(CLOSE,'close')
        self.assertNotEqual(self.v.turn(CLOSE)[1]['route'],'flattering_letter')

    def test_no_unjustified_advice(self):
        self.check(OPEN,'opening')
        self.assertNotEqual(self.v.turn(QUESTION)[1]['route'],'flattering_letter')
        self.assertNotEqual(self.v.turn(KNOW)[1]['route'],'flattering_letter')

    def test_quote_negation_compound(self):
        for q in ['She said, "'+OPEN+'"', 'I did not receive a flattering letter today. The writer wants a favour.',OPEN+' What color do you like?', 'If '+OPEN]:
            self.assertNotEqual(self.v.turn(q)[1]['route'],'flattering_letter')

    def test_expired_on_pivot(self):
        self.check(OPEN,'opening')
        self.v.turn("What is your favourite colour?")
        self.assertNotEqual(self.v.turn(REQUEST)[1]['route'],'flattering_letter')

    def test_exact_binding_and_isolation(self):
        self.check(OPEN,'opening')
        self.assertNotEqual(FlatteringLetterVisit(Individual(),"another").turn(REQUEST)[1]['route'],'flattering_letter')
        self.v.history[-1]=(OPEN,'Different delivered reply.')
        self.assertNotEqual(self.v.turn(REQUEST)[1]['route'],'flattering_letter')

    def test_existing_routes(self):
        a=OverdueLoanVisit(Individual(),'v')
        b=FlatteringLetterVisit(Individual(),'v')
        for q in ['Good evening.','My neighbour lent me a book, and I have kept it longer than I intended.','I have the book at home, quite unharmed.','I can return it tomorrow.','Good night.']:
            x,y=a.turn(q),b.turn(q)
            self.assertEqual(x[0],y[0])
            self.assertEqual(x[1]['route'],y[1]['route'])
