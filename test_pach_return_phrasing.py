import json,pathlib,unittest
from pach import Individual
from pach_two_suspensions import TwoSuspensionsVisit,_FLAGS
from pach_return_phrasing import ReturnPhrasingVisit,ordinary_return_topic

P=pathlib.Path(__file__).parent/'evaluation/evidence/2026-12-28-return-phrasing'
CASES=json.loads((P/'cases.json').read_text())
EXPECTED=json.loads((P/'expected.json').read_text())

class ReturnPhrasingTests(unittest.TestCase):
    def test_matched(self):
        count=0
        for name,turns in CASES.items():
            a,b=TwoSuspensionsVisit(Individual(),name),ReturnPhrasingVisit(Individual(),name)
            exp=EXPECTED[name]; axes={}
            for i,q in enumerate(turns):
                x,t=a.turn(q);y,u=b.turn(q)
                if u.get('route')=='testimony_release' or u.get('testimony_release_custody'):
                    s=b._suspended_testimony
                    axes[s[1][2]]=s[2:4]
                t.pop('elapsed_ms',None);u.pop('elapsed_ms',None)
                if exp['route'] and i==len(turns)-2:
                    self.assertIn(t['route'],('repair','opinion500'))
                    self.assertEqual(u['route'],exp['route'])
                    self.assertEqual(u['topic'],exp['topic'])
                    self.assertEqual((u['source_relation'],u['dispute_basis']),axes[exp['topic']])
                    self.assertTrue(all(u[k] is False for k in _FLAGS))
                    count+=1
                elif exp['route'] and i==len(turns)-1:
                    self.assertEqual(u['route'],'earlier_testimony_status' if exp['route']=='earlier_testimony_reentry' else 'reopened_testimony_verification')
                    self.assertTrue(all(u[k] is False for k in _FLAGS))
                else:self.assertEqual((x,t),(y,u),name)
                self.assertEqual(b.history[-1],(q,y))
        self.assertEqual(count,72)
    def test_parser_positive_negative(self):
        topic='discovery named for its sponsor'
        for q in ('May we revisit the testimony about {}?','I would like to return to what the witnesses said about {}.',"Let’s go back to the accounts concerning {}."):
            self.assertEqual(ordinary_return_topic(q.format(topic)),topic)
        for q in ('Go back to {}.','May we revisit {}?','Do not go back to the testimony about {}.','May we revisit the testimony about {} and gin?','May we revisit the testimony about {}? And what else?', 'He said: "May we revisit the testimony about {}?"'):
            self.assertIsNone(ordinary_return_topic(q.format(topic)),q)
    def test_semantic_precedence_is_gated(self):
        turns=CASES['0-earlier-0']
        for fault in ('none','actor','first','second','gap','fresh'):
            b=ReturnPhrasingVisit(Individual(),'active')
            if fault!='fresh':
                for q in turns[:-2]:b.turn(q)
                first,span,second=b._earlier
                if fault=='actor':b.visitor='other'
                elif fault in ('first','second','gap'):
                    ix={'first':first[0][1],'second':second[0][1],'gap':span[2][1]}[fault]
                    b.history[ix-1]=('changed','changed')
            _,u=b.turn(turns[-2])
            self.assertEqual(u['route']=='earlier_testimony_reentry',fault=='none',fault)
            self.assertIsNone(b._explicit_return)
    def test_latest_tamper_not_reopened(self):
        turns=CASES['0-single-0']
        for faulty in (True,False):
            b=ReturnPhrasingVisit(Individual(),'active')
            for q in turns[:-2]:b.turn(q)
            if faulty:b.history[b._suspended_testimony[0][1]-1]=('changed','changed')
            _,u=b.turn(turns[-2])
            self.assertEqual(u['route']=='testimony_reentry',not faulty)
