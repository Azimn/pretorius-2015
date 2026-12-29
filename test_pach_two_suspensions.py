import json,pathlib,unittest
from pach import Individual
from pach_habit_release_custody import HabitReleaseCustodyVisit
from pach_two_suspensions import TwoSuspensionsVisit,_FLAGS
from pach_testimony_reentry import return_topic
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-two-suspensions/cases.json').read_text())
class TestTwoSuspensions(unittest.TestCase):
    def test_matched(self):
        count=0
        for name,turns in CASES.items():
            a,b=HabitReleaseCustodyVisit(Individual(),name),TwoSuspensionsVisit(Individual(),name)
            first_axes=None
            for q in turns:
                x,t=a.turn(q);y,u=b.turn(q)
                if first_axes is None and (u["route"]=="testimony_release" or u.get("testimony_release_custody")):
                    first_axes=b._suspended_testimony[2:4]
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if u['route'] in ('earlier_testimony_reentry','earlier_testimony_status'):
                    self.assertTrue(name.endswith(('-earlier','-repeat')))
                    self.assertEqual(t['route'],'repair')
                    self.assertTrue(all(u[k] is False for k in _FLAGS))
                    self.assertEqual(b.history[-1],(q,y))
                    if u['route']=='earlier_testimony_reentry':
                        self.assertEqual(u['topic'],return_topic(q))
                        self.assertEqual((u["source_relation"],u["dispute_basis"]),first_axes)
                        self.assertLess(u['earlier_release_turn'],u['later_release_turn'])
                    count+=1
                elif name.endswith("-repeat") and t["route"]==u["route"]=="repair":
                    self.assertEqual(t,u)
                else:self.assertEqual((x,t),(y,u),name)
        self.assertEqual(count,36)
    def test_tamper(self):
        name='0-relation-first-two-topic-habit-earlier'
        turns=CASES[name]
        for fault in ('actor','first','middle','second',None):
            v=TwoSuspensionsVisit(Individual(),name)
            for q in turns[:-2]:v.turn(q)
            first,span,second=v._earlier
            self.assertIsNotNone(second)
            if fault=='actor':v.visitor='somebody else'
            elif fault:
                ix={'first':first[0][1],'middle':span[3][1],'second':second[0][1]}[fault]
                v.history[ix-1]=('changed','changed')
            self.assertEqual(v.turn(turns[-2])[1]['route']=='earlier_testimony_reentry',fault is None)
    def test_fresh_visit_has_no_receipt(self):
        v=TwoSuspensionsVisit(Individual(),'fresh')
        self.assertEqual(v.turn('May we return to the question of discovery named for its sponsor?')[1]['route'],'repair')
