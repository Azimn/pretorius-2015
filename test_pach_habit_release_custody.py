import json,pathlib,unittest
from pach import Individual
from pach_habit_release_custody import HabitReleaseCustodyVisit
from pach_criteria_verification import CriteriaVerificationVisit
CASES=json.loads((pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-habit-release-custody/cases.json').read_text())
class TestHabitReleaseCustody(unittest.TestCase):
    def test_matched(self):
        hits=0
        for name,turns in CASES.items():
            a,b=CriteriaVerificationVisit(Individual(),name),HabitReleaseCustodyVisit(Individual(),name)
            for q in turns:
                x,t=a.turn(q);y,u=b.turn(q)
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if u.get('testimony_release_custody'):
                    self.assertTrue(name.endswith(('-habit','-old')))
                    self.assertEqual((x,t['route'],t['retrieved']),(y,'habit',u['retrieved']))
                    self.assertEqual(b.history[-1],(q,y))
                    self.assertTrue(all(not u[k] for k in ('verified_fact','evidence_received','independence_verified','opinion_changed','world_state_changed','commitment_created','question_resolved','assent_inferred')))
                    hits+=1
                if name.endswith(('-quoted','-conditional','-compound','-negated')) or name=='no-inquiry':
                    self.assertEqual((x,t),(y,u),name)
        self.assertEqual(hits,12)
    def test_exact_chain_invalidates(self):
        # Find an actual social release which creates a receipt.
        name='0-relation-first-two-topic-habit'
        turns=CASES[name]
        for change in ('actor','close','pair','gap',None):
            v=HabitReleaseCustodyVisit(Individual(),name)
            for i,q in enumerate(turns):
                a,t=v.turn(q)
                if t.get('testimony_release_custody'):break
            else:self.fail('no custody')
            # Advance the one permitted opinion gap, then change the exact stored history.
            self.assertEqual(v.turn(turns[i+1])[1]['route'],'opinion500')
            self.assertEqual(v.turn(turns[i+2])[1]['route'],'opinion500')
            close,slot,r,b,chain,gaps=v._suspended_testimony
            if change=='actor':v.visitor='other'
            elif change:
                index={'close':close[1],'pair':slot[1][0][1],'gap':gaps[-1][1]}[change]
                v.history[index-1]=('changed','changed')
            self.assertEqual(v.turn(turns[i+3])[1]['route']=='testimony_reentry',change is None)
