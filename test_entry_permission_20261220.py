import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_habits import recognize
class EntryPermission(unittest.TestCase):
    def test_greeting_and_entry_same_delivered_invitation(self):
        for raw in ('Good evening, Doctor. May I come in?', 'Good morning. Could I enter?', 'Hello. Might I come in, please?'):
            v=RecollectionVisit(Individual(),'Guest')
            line,trace=v.turn(raw)
            self.assertEqual(trace['covered'],[0,1])
            self.assertEqual(trace['unhandled'],[])
            self.assertEqual(line.count('Do come in.'),1)
            self.assertEqual(v.history[-1],(raw,line))
            self.assertEqual(trace['calls'],0)
    def test_standalone_permission(self):
        v=RecollectionVisit(Individual(),'Guest')
        line,t=v.turn('May I come in?')
        self.assertEqual(line,'Do come in.')
        self.assertEqual(t['covered'],[0])
    def test_unsupported_forms_not_entry(self):
        for raw in ('May I come in if Henry is there?', 'He said “May I come in?”', 'I may come in.', 'May I not come in?', 'May I come in with a stranger?'):
            move=recognize(raw,None)
            self.assertFalse(move and move.key=='entry',raw)
    def test_independent_question_remains_unhandled(self):
        v=RecollectionVisit(Individual(),'Guest')
        line,t=v.turn('Good evening, Doctor. May I come in? What is the population of Saturn?')
        self.assertEqual(t['covered'],[0,1])
        self.assertEqual(t['unhandled'],[2])
        self.assertIn("can't answer",line)
