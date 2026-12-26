import unittest
from pach import Individual
from pach_notice_servant import NoticeServantVisit
from pach_scientific_attribution import ScientificAttributionVisit

class ScientificAttributionTests(unittest.TestCase):
    def visit(self,start="The needle moved."):
        v=ScientificAttributionVisit(Individual(),"visitor")
        v.turn(start)
        return v
    def test_derivative_not_second_observation(self):
        v=self.visit()
        r,t=v.turn("My assistant says the needle moved.")
        self.assertEqual(t["reported_basis"],"unknown")
        self.assertFalse(t["verified_fact"])
        r,t=v.turn("He was repeating my account.")
        self.assertEqual(t["reported_basis"],"reported_derivative")
        self.assertIn("not count them twice",r)
        self.assertIn("no established second observation",v.turn("Does that prove it?")[0])
        self.assertIn("separate observation",v.turn("What would you try next?")[0])
    def test_distinct_basis_and_conflict(self):
        v=self.visit()
        v.turn("My assistant says the needle did not move.")
        r,t=v.turn("He made a separate observation.")
        self.assertEqual((t["visitor_positive"],t["third_party_positive"],t["reported_basis"]),(True,False,"reported_separate"))
        self.assertFalse(t["observation_count_verified"])
        self.assertIn("disagreement",r)
        self.assertIn("reconcile",v.turn("Does that prove it?")[0])
    def test_visitor_and_basis_corrections(self):
        v=self.visit()
        v.turn("My assistant says the needle moved.")
        v.turn("He made a separate observation.")
        t=v.turn("Actually, he was repeating my account.")[1]
        self.assertEqual(t["reported_basis"],"reported_derivative")
        t=v.turn("No, the needle did not move.")[1]
        self.assertEqual((t["visitor_positive"],t["third_party_positive"]),(False,True))
        self.assertEqual(v.individual.visitor_reports,{})
    def test_rejected_cases_and_expiry(self):
        for start,q in [
            ("The needle moved.",'"My assistant says the needle moved."'),
            ("The needle moved.","If my assistant says the needle moved."),
            ("The needle moved.","My assistant says the bell rang."),
            ("The needle moved.","My assistant says the needle stopped."),
            ("The needle moved under a load.","My assistant says the needle moved."),
            ("The needle moved. The bell rang.","My assistant says the needle moved."),
            ("The needle moved.","My assistant does not say the needle moved."),
            ("The needle moved.","My assistant says the needle moved. Fetch my coat.")]:
            v=self.visit(start);self.assertNotEqual(v.turn(q)[1]["route"],"scientific_attribution")
            self.assertNotEqual(v.turn("He made a separate observation.")[1]["route"],"scientific_attribution")
        v=self.visit();v.turn("My assistant says the needle moved.")
        v.turn("Good evening.")
        self.assertNotEqual(v.turn("He made a separate observation.")[1]["route"],"scientific_attribution")
    def test_source_variation_and_uncertainty(self):
        v=self.visit("The bell rang.")
        t=v.turn("The laboratory assistant reports that the bell rang.")[1]
        self.assertEqual(t["third_party_source"],"the laboratory assistant")
        t=v.turn("I do not know whether he saw it.")[1]
        self.assertEqual(t["reported_basis"],"unknown")
        self.assertFalse(t["verified_fact"])
if __name__=="__main__":unittest.main()
