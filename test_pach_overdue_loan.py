import unittest
from pach import Individual
from pach_overdue_loan import OverdueLoanVisit
from pach_preference_phrasing import PreferencePhrasingVisit

OPEN="My neighbour lent me a book, and I have kept it longer than I intended."
INTACT="I have the book at home, quite unharmed."
RETURN="I can return it tomorrow."

class LoanTests(unittest.TestCase):
    def setUp(self):
        self.v=OverdueLoanVisit(Individual(),"visitor")
    def check(self,q,kind):
        r,t=self.v.turn(q)
        self.assertEqual(t["route"],"overdue_loan")
        self.assertEqual(t["answer_kind"],kind)
        self.assertFalse(t["verified_fact"])
        self.assertFalse(t["commitment_created"])
        self.assertEqual(t["calls"],0)
        return r
    def test_chain(self):
        self.check(OPEN,"opening");self.check(INTACT,"condition")
        self.check("An apology ought to be sufficient. Do you think otherwise?","apology")
        self.check(RETURN,"intent")
        self.assertNotEqual(self.v.turn(RETURN)[1]["route"],"overdue_loan")
    def test_compound_intent(self):
        self.check(OPEN,"opening");self.check(INTACT,"condition")
        self.check("I can return it tomorrow. I would rather not make a lengthy apology.","intent_and_apology")
        self.check("I shall take it back tomorrow.","intent")
        self.assertNotEqual(self.v.turn(RETURN)[1]["route"],"overdue_loan")
    def test_mismatched_item_and_expiry(self):
        self.check(OPEN,"opening")
        self.assertNotEqual(self.v.turn("I have the telescope at home, quite unharmed.")[1]["route"],"overdue_loan")
        self.assertNotEqual(self.v.turn(INTACT)[1]["route"],"overdue_loan")
    def test_boundary_and_instance(self):
        self.check(OPEN,"opening")
        fresh=OverdueLoanVisit(Individual(),"visitor2")
        self.assertNotEqual(fresh.turn(INTACT)[1]["route"],"overdue_loan")
        self.v.turn("Let's talk about something else.")
        self.assertNotEqual(self.v.turn(INTACT)[1]["route"],"overdue_loan")
    def test_guard(self):
        for q in ('If '+OPEN, 'She said, "'+OPEN+'"',OPEN.replace("lent","did not lend"),OPEN.replace("kept","not kept"),OPEN+" What is your favorite color?"):
            self.assertNotEqual(self.v.turn(q)[1]["route"],"overdue_loan")
    def test_binding(self):
        self.check(OPEN,"opening")
        self.v.history[-1]=(OPEN,"A different reply.")
        self.assertNotEqual(self.v.turn(INTACT)[1]["route"],"overdue_loan")
    def test_no_overwrite_existing_routes(self):
        for q in ["Good evening.","I borrowed a brass paperweight.","What did I borrow?","Good night."]:
            a=PreferencePhrasingVisit(Individual(),"v")
            b=OverdueLoanVisit(Individual(),"v")
            self.assertEqual(a.turn(q)[0],b.turn(q)[0])
