import json,unittest
from pathlib import Path
from pach import Individual
from pach_reassess_repeat import ReassessRepeatVisit
CASES=json.loads((Path(__file__).parent/'evaluation/evidence/2026-12-28-reassess-repeat/cases.json').read_text())
class ReassessRepeatTest(unittest.TestCase):
    def test_matched(self):
        for name,turns in CASES.items():
            v=ReassessRepeatVisit(Individual(),name)
            rows=[]
            for q in turns:
                r,t=v.turn(q)
                if t['route']=='reassess_repeat':
                    rows.append(r)
                    self.assertEqual(v.history[-1],(q,r))
                    for k in ('verified_fact','evidence_received','opinion_changed','world_state_changed','commitment_created','assent_inferred','question_resolved'):
                        self.assertIs(t[k],False)
                    self.assertNotEqual(r,v.history[-2][1])
            self.assertEqual(len(rows),int(name.endswith(('-repeat','-rephrase','-plain','-third'))),name)
    def test_tamper_and_actor(self):
        for target in ('assessment','ack','report','question','closure','actor'):
            a=ReassessRepeatVisit(Individual(),'a')
            seq=CASES['0-report-ack-repeat']
            for q in seq[:-1]:a.turn(q)
            assessment,(report,(question,closed),topic,kind),ack=a._repeat_view
            if target=='actor':a.visitor='b'
            else:
                ix={'assessment':assessment[1],'ack':ack[1],'report':report[1],'question':question[1],'closure':closed[0][1]}[target]-1
                a.history[ix]=(a.history[ix][0],'A different delivered reply.')
            self.assertNotEqual(a.turn(seq[-1])[1]['route'],'reassess_repeat',target)
    def test_cross_visit(self):
        a=ReassessRepeatVisit(Individual(),'a'); b=ReassessRepeatVisit(Individual(),'b')
        for q in CASES['0-report-direct-repeat'][:-1]:a.turn(q)
        self.assertNotEqual(b.turn('Does that alter your opinion?')[1]['route'],'reassess_repeat')
    def test_direction(self):
        for kind,expected in (('report','contradict its maker'),('counter','desired result'),('unknown','Suspended')):
            a=ReassessRepeatVisit(Individual(),'a')
            for q in CASES[f'1-{kind}-direct-rephrase']:r,t=a.turn(q)
            self.assertIn(expected,r)
