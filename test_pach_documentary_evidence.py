import unittest
from pach import Individual
from pach_documentary_evidence import DocumentaryEvidenceVisit
class DocumentaryEvidenceTests(unittest.TestCase):
 def visit(self,statement="The needle moved."):
  v=DocumentaryEvidenceVisit(Individual(),"visitor");v.turn(statement);return v
 def test_copy(self):
  v=self.visit();t=v.turn("My notebook records that the needle moved.")[1]
  self.assertEqual(t["reported_basis"],"unknown")
  self.assertFalse(t["document_inspected"])
  self.assertEqual(v.turn("It is a copy of my account.")[1]["reported_basis"],"reported_copy")
  self.assertIn("not established a second observation",v.turn("Does that prove it?")[0])
  self.assertEqual(v.individual.visitor_reports,{})
 def test_conditions(self):
  v=self.visit("The mirror darkened under a load.")
  t=v.turn("My journal records that the mirror did not darken without a load.")[1]
  self.assertEqual((t["visitor_condition"],t["entry_condition"]),("under a load","without a load"))
  self.assertEqual(v.turn("It records an earlier trial.")[1]["reported_basis"],"reported_earlier_trial")
  self.assertIn("different circumstances",v.turn("Does that prove it?")[0])
 def test_basis_revision(self):
  v=self.visit();v.turn("My notebook records that the needle moved.");v.turn("It records an earlier trial.")
  self.assertEqual(v.turn("Actually, it is a copy of my account.")[1]["reported_basis"],"reported_copy")
 def test_uncertainty(self):
  v=self.visit();v.turn("The laboratory register states that the needle did not move.")
  t=v.turn("I do not know who wrote it.")[1]
  self.assertEqual(t["reported_basis"],"unknown");self.assertFalse(t["verified_fact"])
  self.assertIn("disagree",v.turn("Does that prove it?")[0])
 def test_guards_and_pivot(self):
  for q in ['"My notebook records that the needle moved."',"If my notebook records that the needle moved.","My notebook records that the bell rang.","My notebook records that the needle stopped.","My notebook does not record that the needle moved.","My notebook records that the needle moved. Fetch my coat."]:
   v=self.visit();self.assertNotEqual(v.turn(q)[1]["route"],"documentary_evidence");self.assertNotEqual(v.turn("It records an earlier trial.")[1]["route"],"documentary_evidence")
  v=self.visit();v.turn("My notebook records that the needle moved.");v.turn("Good evening.")
  self.assertNotEqual(v.turn("It records an earlier trial.")[1]["route"],"documentary_evidence")
if __name__=="__main__":unittest.main()
