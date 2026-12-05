import unittest
from unittest.mock import patch
from pretorius import Doctor
from native_bridge import NativeDialogue

class NativeBridgeTests(unittest.TestCase):
    def test_rejoinder_session_and_reset(self):
        calls=[]
        def fake(port,user,bot,message,timeout=8):
            calls.append((user,message))
            return "Good day." if not message else "A useful question."
        n=NativeDialogue()
        with patch("native_bridge.volley",side_effect=fake):
            d=Doctor(":memory:",seed=1,native=n)
            self.assertEqual(d.respond("My experiment failed."),"A useful question.")
            self.assertEqual(d.respond("Yes."),"A useful question.")
            self.assertEqual(calls[1][0],calls[2][0])
            d.respond("Zelpharium is a fictional mineral.")
            self.assertIn("fictional mineral",d.respond("What is zelpharium?"))
            self.assertEqual(len(calls),3)
            d.respond("My experiment failed.")
            self.assertNotEqual(calls[-1][0],calls[1][0])
            self.assertEqual(d.db.execute("SELECT rule_id FROM turns ORDER BY id DESC LIMIT 1").fetchone()[0],"native:fallback")
            d.close()
    def test_failure_and_commands(self):
        n=NativeDialogue()
        with patch("native_bridge.volley",side_effect=OSError("unavailable")) as v:
            d=Doctor(":memory:",seed=1,native=n)
            self.assertTrue(d.respond("My experiment failed."))
            self.assertEqual(n.errors,1)
            d.respond(":restart")
            self.assertEqual(v.call_count,1)
            d.close()
    def test_no_match_uses_reference(self):
        n=NativeDialogue()
        with patch("native_bridge.volley",return_value="P2015_NO_MATCH"):
            d=Doctor(":memory:",seed=1,native=n)
            self.assertNotIn("P2015_NO_MATCH",d.respond("My experiment failed."))
            self.assertEqual(d.db.execute("SELECT rule_id FROM turns ORDER BY id DESC LIMIT 1").fetchone()[0],"fallback")
            d.close()

if __name__=="__main__": unittest.main()
