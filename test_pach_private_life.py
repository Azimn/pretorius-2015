import unittest
from pach import Individual
from pach_private_life import BANK, PrivateLifeVisit

class PrivateLifeTests(unittest.TestCase):
    def setUp(self):
        self.v = PrivateLifeVisit(Individual(), "visitor")

    def turn(self, q):
        r,t = self.v.turn(q)
        self.assertEqual(self.v.history[-1], (q,r))
        self.assertEqual(t["calls"], 0)
        return r,t

    def earn_trust(self):
        for q in ("May I sit down?", "Hello.", "Thank you.", "Good evening.",
                  "We can disagree.", "Hello.", "I beg your pardon.", "Good evening."):
            self.turn(q)
        self.assertEqual(self.v.trust, 4)

    def test_varied_stable_colour(self):
        lines = [self.turn("What is your favourite colour?")[0] for _ in range(3)]
        self.assertEqual(len(set(lines)),3)
        self.assertTrue(all("green" in s.lower() for s in lines))

    def test_unearned_disclosure_and_farming(self):
        for _ in range(10):
            self.turn("Thank you.")
        self.turn("You trust me.")
        self.assertEqual(self.v.trust,1)
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"guarded")
        self.assertEqual(t["events"],[])
        _,t=self.turn("Tell me more.")
        self.assertEqual(t["disclosure"],"exhausted")

    def test_earned_disclosure_is_archive_grounded(self):
        self.earn_trust()
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"guarded")
        _,t=self.turn("Tell me more.")
        self.assertEqual(t["disclosure"],"detail")
        r,t=self.turn("Tell me more.")
        self.assertIn("men",r)
        self.assertEqual(t["disclosure"],"private")
        self.assertIn("E18-003",t["events"])
        self.assertEqual(self.turn("When was that?")[1]["disclosure"],"date")

    def test_respect_then_pivot(self):
        self.turn("Are you gay?")
        self.turn("You needn't tell me.")
        self.assertEqual(self.v.trust,1)
        self.assertNotEqual(self.turn("Tell me more.")[1]["route"],"private_life")

    def test_pressuring_closes_topic(self):
        self.turn("Are you gay?")
        _,t=self.turn("I insist.")
        self.assertEqual(t["disclosure"],"pressure")
        _,t=self.turn("Are you gay?")
        self.assertEqual(t["disclosure"],"exhausted")

    def test_quotes_and_hypotheticals(self):
        for q in ("She asked, 'Are you gay?'", "If you were married, what would you do?"):
            self.assertNotEqual(self.turn(q)[1]["route"],"private_life")

    def test_separate_visitors(self):
        self.earn_trust()
        v=PrivateLifeVisit(self.v.individual,"other")
        self.assertEqual(v.trust,0)
        self.assertEqual(v.turn("Are you gay?")[1]["disclosure"],"guarded")

    def test_no_automatic_private_initiation(self):
        self.turn("Choose a subject.")
        self.assertIsNone(self.v.private_focus)
        self.assertEqual(len(BANK),136)



class AssociationTests(unittest.TestCase):
    def setUp(self):
        from pach import Individual
        self.v = PrivateLifeVisit(Individual(), "visitor")
    def test_ordinary_conversation_leads_to_person(self):
        r,t=self.v.turn("I enjoy the theatre.")
        self.assertEqual(t["route"], "private_life")
        r,t=self.v.turn("Tell me more.")
        self.assertIn("private:stagecraft:detail", t["retrieved"])
        r,t=self.v.turn("Who was he?")
        self.assertIn("private:theodor:guarded", t["retrieved"])
        self.assertNotIn("lover",r.lower())
    def test_unrelated_turn_expires_association(self):
        self.v.turn("I enjoy the theatre.")
        self.v.turn("What is the capital of France?")
        _,t=self.v.turn("Who was he?")
        self.assertNotEqual(t["route"],"private_life")
    def test_ordinary_new_recollections(self):
        _,t=self.v.turn("Do you remember everyone you have met?")
        self.assertEqual(t["route"],"private_life")
        r,t=self.v.turn("Tell me more.")
        self.assertIn("spectacles",r)
    def test_origin_not_used_as_identity(self):
        from pach_private_life import BANK
        self.assertEqual(len(BANK),136)
        _,t=self.v.turn("Do you embroider?")
        self.assertEqual(t["route"],"private_life")
        self.assertNotIn("origin",t)
    def test_quote_does_not_open_association(self):
        _,t=self.v.turn('She said, "I enjoy the theatre."')
        self.assertNotEqual(t["route"],"private_life")

class StoryTests(unittest.TestCase):
    def setUp(self):
        self.v=PrivateLifeVisit(Individual(),"visitor")
    def test_beautiful_creatures_natural_statement(self):
        r,t=self.v.turn("Your miniatures are beautiful.")
        self.assertIn("private:beautiful_creatures:opening",t["retrieved"])
        self.assertEqual(t["calls"],0)
    def test_repeat_story_with_alternate_details(self):
        self.v.turn("Tell me about your newspaper interview.")
        r,t=self.v.turn("Tell me more.")
        self.assertEqual(t["story_tellings"],1)
        r2,t2=self.v.turn("Tell me that story again.")
        self.assertNotEqual(r,r2)
        self.assertEqual(t2["story_tellings"],2)
        r,t=self.v.turn("You've told me that before.")
        self.assertEqual(t["disclosure"],"release")
        self.assertIsNone(self.v.private_focus)
    def test_no_false_heard_acknowledgement(self):
        self.v.turn("What do you think of beauty?")
        _,t=self.v.turn("You've told me that before.")
        self.assertNotEqual(t["route"],"private_life")
    def test_story_request_no_private_selection(self):
        for _ in range(60):
            _,t=self.v.turn("Tell me a story.")
            self.assertEqual(t["calls"],0)
            self.assertEqual(t["disclosure"],"detail")
            key=t["retrieved"][0].split(":")[1]
            self.assertEqual(BANK[key].gate,0)
    def test_jolivet_guarded(self):
        _,t=self.v.turn("Who was Jolivet?")
        self.assertEqual(t["disclosure"],"guarded")
        self.assertEqual(t["events"],[])
    def test_wilde_is_period_appropriate(self):
        _,t=self.v.turn("Have you read Dorian Gray?")
        self.assertIn("private:dorian_gray:opening",t["retrieved"])

class CoverageExpansionTests(unittest.TestCase):
    def setUp(self):
        self.v=PrivateLifeVisit(Individual(),"visitor")
    def test_declaration_and_local_disagreement(self):
        _,t=self.v.turn("I love cats.")
        self.assertIn("private:cats:opening",t["retrieved"])
        r,t=self.v.turn("Cats are selfish.")
        self.assertEqual(t["move_act"],"challenge")
        self.assertEqual(t["calls"],0)
    def test_aesthetic_objection_not_generic(self):
        self.v.turn("Your miniatures are beautiful.")
        r,t=self.v.turn("They are not ornaments.")
        self.assertIn("ornament",r)
        self.assertEqual(t["disclosure"],"rejoinder")
    def test_context_does_not_resolve_after_pivot(self):
        self.v.turn("I love cats.")
        self.v.turn("Do you like trains?")
        _,t=self.v.turn("Cats are selfish.")
        self.assertNotIn("move_id",t)
    def test_older_literature(self):
        for q,key in (("Have you read Faust?","goethe"),("Have you read Huysmans?","huysmans"),("Have you read Jekyll and Hyde?","jekyll")):
            _,t=self.v.turn(q)
            self.assertIn("private:"+key+":opening",t["retrieved"])
    def test_move_bank_integrity(self):
        from pach_private_life import MOVES
        self.assertEqual(len(MOVES),87)
        self.assertEqual(len({m[0] for m in MOVES}),len(MOVES))
        self.assertTrue(all(m[1] in BANK for m in MOVES))
    def test_unrelated_quotes(self):
        self.v.turn("I love cats.")
        _,t=self.v.turn('He said, "Cats are selfish."')
        self.assertNotIn("move_id",t)

class NewEverydayCoverage(unittest.TestCase):
    def setUp(self):
        self.v=PrivateLifeVisit(Individual(),"visitor")
    def test_music_and_art(self):
        for q,key in (("Do you like opera?","opera"),("I like poetry.","poetry"),("What do you think of Darwin?","darwin")):
            _,t=self.v.turn(q)
            self.assertIn("private:"+key+":opening",t["retrieved"])
    def test_miniature_king(self):
        _,t=self.v.turn("Tell me about the king.")
        self.assertIn("private:the_king:opening",t["retrieved"])
        r,t=self.v.turn("He sounds like you.")
        self.assertEqual(t["move_act"],"amusement")
        self.assertIn("taller",r)
    def test_ordinary_statement_and_challenge(self):
        self.v.turn("I like rain.")
        r,t=self.v.turn("Rain is beautiful.")
        self.assertEqual(t["move_act"],"challenge")
        self.assertIn("papers",r)
    def test_related_topic(self):
        self.v.turn("Do you like walking?")
        self.v.turn("Tell me more.")
        _,t=self.v.turn("Tell me something related.")
        self.assertIn("private:old_age:opening",t["retrieved"])

if __name__ == "__main__":
    unittest.main()
