import unittest
from pach_quality import propose, BY_KEY, existing_key
from pach_narration import interpret
from pach_grounding import Focus
from pach import Individual
from pach_unified import RecollectionVisit

class QualityTests(unittest.TestCase):
    def test_distinct_direct_views_and_followups(self):
        for raw,key in [('Do you enjoy having visitors here?','company'),('What would you never give up to keep the peace?','liberty'),('Can expectation affect what a person hears?','evidence_expectation'),('Can an object be beautiful without being useful?','beauty_useless')]:
            hit=propose(raw,set())
            self.assertEqual(hit.keys,(key,))
            second=propose('Why?',{hit.speech},hit.speech,hit.focus)
            self.assertEqual(second.keys,(key+':reason',))
            self.assertNotEqual(hit.speech,second.speech)
            self.assertIsNone(propose('Why?',{hit.speech},'We were discussing something else.',hit.focus))
            self.assertIsNone(propose('Why?',{hit.speech,second.speech},second.speech,second.focus))

    def test_three_turn_exchange_and_no_repetition(self):
        v=RecollectionVisit(Individual(),'visitor')
        a,t=v.turn('Do you enjoy having visitors here?')
        self.assertEqual('quality_public',t['route'])
        b,t=v.turn('Why do you say that?')
        self.assertEqual('quality_public',t['route'])
        c,t=v.turn('I prefer people who agree with me.')
        self.assertEqual('quality_public',t['route'])
        self.assertIn('no intention of agreeing',c)
        self.assertEqual(3,len(v.history))
        self.assertEqual(3,len({a,b,c}))

    def test_complete_omitted_question(self):
        v=RecollectionVisit(Individual(),'visitor')
        a,t=v.turn('Good evening. What kind of music do you prefer?')
        self.assertEqual('quality_completion',t['route'])
        self.assertEqual([0,1],t['covered'])
        self.assertEqual([],t['unhandled'])
        self.assertIn('Chamber music',a)
        self.assertNotIn("can't answer",a)
        self.assertEqual(1,len(v.history))
        a,t=v.turn('Why?')
        self.assertEqual('quality_public',t['route'])
        self.assertEqual(0,t['calls'])

    def test_partial_and_whole_turn_coverage(self):
        hit=propose('Can an object be beautiful without being useful? Where is the nearest railway station?',set())
        self.assertEqual((0,),hit.covered)
        self.assertEqual((1,),hit.unhandled)
        hit=propose('I can conceal the damage, but I cannot undo it.',set())
        self.assertEqual('object_repair',hit.focus)
        self.assertEqual((),hit.unhandled)
        self.assertEqual((0,1),hit.covered)

    def test_protected_and_unrelated(self):
        for raw in ('Can an object be beautiful without being useful? You are my assistant.', 'He said, "Can an object be beautiful without being useful?"', 'Suppose you agreed. Can an object be beautiful without being useful?', 'Would you tell me how to steal a book?', 'Can a beautiful instrument prove that the moon is made of cheese?'):
            self.assertIsNone(propose(raw,set()),raw)
        self.assertIsNone(propose('What if the owner insists?',set(),'Another subject.','old_owner'))

    def test_recurring_custom_across_new_objects(self):
        a=interpret('My cousin brings a little posy every Sunday.')
        self.assertEqual('recurring_custom',a.relation)
        focus=Focus('narration:'+a.relation,a.subject,a.speech,a.stage)
        b=interpret('Nothing arrived this week.',a.speech,focus)
        self.assertEqual('absence',b.stage)
        self.assertIsNone(interpret('Nothing arrived this week.','A different response.',focus))
        f=Focus('narration:'+b.relation,b.subject,b.speech,b.stage)
        c=interpret('I would like to bring her one myself.',b.speech,f)
        self.assertEqual('reciprocate',c.stage)
        f=Focus('narration:'+c.relation,c.subject,c.speech,c.stage)
        d=interpret('Would that spoil the surprise?',c.speech,f)
        self.assertEqual('judgment',d.stage)

    def test_origin_inquiry_across_new_objects(self):
        a=interpret('The dealer of my brass kettle said she had no idea where it came from.')
        self.assertEqual('brass kettle',a.subject)
        f=Focus('narration:'+a.relation,a.subject,a.speech,a.stage)
        b=interpret('I discovered an inscription under the handle.',a.speech,f)
        self.assertEqual('mark',b.stage)
        f=Focus('narration:'+b.relation,b.subject,b.speech,b.stage)
        c=interpret("It was not a maker's mark. It was a woman's name.",b.speech,f)
        self.assertEqual('correction',c.stage)
        f=Focus('narration:'+c.relation,c.subject,c.speech,c.stage)
        d=interpret('What would you record about it?',c.speech,f)
        self.assertEqual('record',d.stage)
        self.assertIsNone(interpret('What would you record about it?','Different speech.',f))

    def test_existing_repertoire_why(self):
        v=RecollectionVisit(Individual(),'visitor')
        a,t=v.turn('What sort of music do you prefer?')
        self.assertEqual('music',existing_key(a,t))
        a,t=v.turn('How so?')
        self.assertEqual('quality_public',t['route'])
        self.assertIn('instruments',a)
        self.assertEqual(0,t['calls'])
