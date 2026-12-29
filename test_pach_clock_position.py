import json,unittest
from pathlib import Path
from pach import Individual
from pach_clock_position import ClockPositionVisit,clock_move

class ClockPositionTests(unittest.TestCase):
    def test_frozen_routes(self):
        cases=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-29-clock-position/cases.json').read_text())
        expected={'broad':[2,3,4],'details':[1,2,3,4],'alternate':[2,3],'repeat':[2],'closed':[2,3]}
        for name,qs in cases.items():
            v=ClockPositionVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route'].startswith('clock_position_'),i in expected.get(name,[]),(name,i,r))
                if i in expected.get(name,[]):
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertEqual(t['calls'],0)
                    for f in ('verified_fact','verified_cause','experiment_performed','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_receipt_and_visitors(self):
        a,b=ClockPositionVisit(Individual(),'A'),ClockPositionVisit(Individual(),'B')
        q="My hall clock stops whenever I move it onto a particular shelf. On the mantel it works perfectly."
        d="It seems that the position matters, at least."
        a.turn(q)
        self.assertEqual(b.turn(d)[1]['route'],'repair')
        a.history[-1]=(q,"not delivered")
        self.assertEqual(a.turn(d)[1]['route'],'repair')
    def test_move_scope(self):
        self.assertIsNone(clock_move("It seems that the position does not matter, at least.","cause"))
        self.assertIsNone(clock_move("It seems that the position matters, at least.","position"))
        self.assertIsNone(clock_move("I'm not sure I can tell you more about that.","opening"))
        self.assertEqual(clock_move("It seems that the position matters, at least.","cause"),"position")
