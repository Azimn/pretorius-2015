import json,unittest
from pathlib import Path
from pach import Individual
from pach_invitation_limits import InvitationLimitsVisit,invitation_limit,_ASKED

P=Path(__file__).parent/'evaluation/evidence/2026-12-29-invitation-limits/cases.json'
class InvitationLimitsTests(unittest.TestCase):
    def test_frozen_routes(self):
        expected={'full':[3],'opening':[1],'preference':[2],'unknown_judgment':[2],'repeat':[2]}
        for name, qs in json.loads(P.read_text()).items():
            v=InvitationLimitsVisit(Individual(),name)
            for i,q in enumerate(qs):
                r,t=v.turn(q)
                self.assertEqual(t['route']=='invitation_limits',i in expected.get(name,[]),(name,i,r))
                if t['route']=='invitation_limits':
                    self.assertEqual(t['promise_status'],'unknown')
                    self.assertEqual(v.history[-1],(q,r))
                    self.assertTrue(t['discussion_closed'])
                    self.assertIsNone(v._obligation)
                    for f in ('verified_fact','commitment_created','physical_action'):
                        self.assertFalse(t[f])
    def test_receipt_isolation(self):
        cases=json.loads(P.read_text());o,u=cases['opening']
        a,b=InvitationLimitsVisit(Individual(),'A'),InvitationLimitsVisit(Individual(),'B')
        a.turn(o)
        self.assertNotEqual(b.turn(u)[1]['route'],'invitation_limits')
        a.history[-1]=(o,'not delivered')
        self.assertNotEqual(a.turn(u)[1]['route'],'invitation_limits')
    def test_scope(self):
        q="I cannot say whether I accepted.";p=next(iter(_ASKED))
        self.assertTrue(invitation_limit(q,'unknown',p))
        for status in ('accepted','unaccepted'):
            self.assertFalse(invitation_limit(q,status,p))
        self.assertFalse(invitation_limit(q,'unknown','Have you repaired the clock?'))
        self.assertFalse(invitation_limit(q+' Please accept for me.','unknown',p))
