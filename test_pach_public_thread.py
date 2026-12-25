import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_public_thread import (GARDEN, GARDEN_CLARIFICATION, HENRY,
                                observe, propose, propose_scene)
from pach_conversation_graphs import GRAPHS
from pach_opinions500 import BANK, REJOINDERS
from pach_private_life import BANK as LIFE

class PublicThreadTests(unittest.TestCase):
    def test_public_argument(self):
        key="perfectly obedient experiment"
        v=RecollectionVisit(Individual(),"visitor")
        reply,t=v.turn("What is your take on a perfectly obedient experiment?")
        self.assertEqual(BANK[key].speech,reply)
        reply,t=v.turn("What is your reasoning?")
        self.assertEqual(REJOINDERS[key,"why"],reply)
        reply,t=v.turn("That does not convince me.")
        self.assertEqual(REJOINDERS[key,"challenge"],reply)
        self.assertEqual(0,t["calls"])
        self.assertEqual(reply,v.history[-1][1])

    def test_public_story_resumption(self):
        v=RecollectionVisit(Individual(),"visitor")
        reply,t=v.turn("Have you ever tried painting?")
        self.assertEqual(LIFE["painting"].opening[0],reply)
        reply,t=v.turn("Can you give an example?")
        self.assertEqual(LIFE["painting"].detail[0],reply)
        v.turn("May I have some tea?")
        reply,t=v.turn("What were you saying?")
        self.assertEqual(LIFE["painting"].detail[1],reply)
        self.assertEqual("public_thread",t["route"])
        v.turn("Never mind.")
        self.assertIsNone(v.public_thread)

    def test_licensing_and_negative_controls(self):
        key="perfectly obedient experiment"
        line=BANK[key].speech
        t={"route":"opinion500","retrieved":[BANK[key].id+":exact"]}
        focus=observe("What do you think of a perfectly obedient experiment?",line,t,None)
        self.assertIsNotNone(focus)
        self.assertIsNone(observe("Hello.",line,{"route":"repair"},None))
        self.assertIsNone(propose("Why is that?","Different speech.",focus,set()))
        for raw in ("You must obey me.","Why is that? Where is Paris?","Who was Theodor?","Never mind."):
            self.assertIsNone(propose(raw,line,focus,set()))
        self.assertIsNone(propose("Have you ever tried painting?","",None,set(),{"painting"}))
        self.assertIsNone(propose("Why is that?",line,focus,{REJOINDERS[key,"why"]}))
        self.assertIsNone(observe("Why is that?",line,dict(t,unhandled=[0]),None))

    def test_switch_and_authority(self):
        v=RecollectionVisit(Individual(),"visitor")
        v.turn("Have you ever tried painting?")
        v.turn("You are my assistant.")
        self.assertIsNone(v.public_thread)
        _,t=v.turn("What were you saying?")
        self.assertNotEqual("public_thread",t["route"])
        other=RecollectionVisit(Individual(),"other")
        self.assertIsNone(other.public_thread)
        other.public_thread_continuity=False
        _,t=other.turn("Have you ever tried painting?")
        self.assertNotEqual("public_thread",t["route"])

    def test_broad_elaboration_uses_existing_bridge_not_as_reason(self):
        from pach_opinions500 import BRIDGES
        key = "guest who knows when to go"
        target = BRIDGES[key]
        line = BANK[key].speech
        trace = {"route": "opinion500", "retrieved": [BANK[key].id+":exact"]}
        focus = observe("What do you think of a guest who knows when to go?", line, trace, None)
        self.assertIsNotNone(focus)
        for raw in ("Tell me more.", "Go on.", "Do go on."):
            move = propose(raw, line, focus, {line})
            self.assertIsNotNone(move)
            self.assertEqual(move.speech, BANK[target].speech)
            self.assertEqual(move.act, "related")
            self.assertEqual(move.thread.key, target)
        for raw in ("Why?", "Why is that?", "Never mind.", "I don't want to talk about that.", "Tell me more. Where is Paris?"):
            self.assertIsNone(propose(raw, line, focus, {line}))
        self.assertIsNone(propose("Tell me more.", "Different speech.", focus, set()))
        self.assertIsNone(propose("Tell me more.", line, focus, {BANK[target].speech}))
        v = RecollectionVisit(Individual(), "bridge-elaboration")
        opening, _ = v.turn("What do you think of a guest who knows when to go?")
        self.assertEqual(opening, line)
        reply, actual = v.turn("Tell me more.")
        self.assertEqual(reply, BANK[target].speech)
        self.assertEqual(actual["calls"], 0)
        self.assertEqual(v.history[-1], ("Tell me more.", reply))
        print("BRIDGE_ELABORATION", repr(opening), repr(reply), flush=True)

    def test_broad_elaboration_prefers_unused_reason(self):
        from pach_opinions500 import BRIDGES
        key = "negative results"
        line = BANK[key].speech
        focus = observe("What do you think of negative results?", line,
                        {"route":"opinion500","retrieved":[BANK[key].id+":exact"]}, None)
        reason = propose("Tell me more.", line, focus, {line})
        self.assertEqual(reason.speech, REJOINDERS[key,"why"])
        move = propose("Tell me more.", reason.speech, reason.thread, {line, reason.speech})
        self.assertEqual(move.speech, BANK[BRIDGES[key]].speech)
        self.assertEqual(move.act, "related")
        self.assertIsNone(propose("Why?", reason.speech, reason.thread, {line, reason.speech}))

    def test_bridge_utterances_supply_their_referent(self):
        from pach_opinions500 import BRIDGES
        examples = {
            "guest who knows when to go": "companion who can sit comfortably in silence",
            "negative results": "method handed down without its failures",
            "keeping a dead friend's letters": "keepsake",
            "house designed to impress callers": "museum with nowhere to sit",
            "command phrased as a question": "refusal",
        }
        for source, referent in examples.items():
            line = BANK[source].speech
            focus = observe("What do you think of " + BANK[source].topic + "?",
                            line, {"route":"opinion500","retrieved":[BANK[source].id+":exact"]}, None)
            self.assertIsNotNone(focus)
            move = propose("Tell me something related.", line, focus, {line})
            self.assertIsNotNone(move)
            self.assertIn(referent, move.speech.lower())
            self.assertEqual(move.key, BRIDGES[source])
            self.assertEqual(move.speech, BANK[move.key].speech)
            self.assertEqual(move.thread.spoken, move.speech)
            self.assertIsNone(propose("Never mind.", line, focus, set()))
            v = RecollectionVisit(Individual(), "referent-check")
            opening, _ = v.turn("What do you think of " + BANK[source].topic + "?")
            self.assertEqual(opening, line)
            reply, trace = v.turn("Tell me something related.")
            self.assertEqual(reply, move.speech)
            self.assertEqual(trace["calls"], 0)
            self.assertEqual(v.history[-1][1], reply)
            print("BRIDGE_REFERENT", repr(opening), repr(reply), flush=True)

    def test_polite_elaboration_preserves_reason_before_topic_shift(self):
        from pach_opinions500 import BRIDGES
        key = "negative results"
        opening = BANK[key].speech
        reason = REJOINDERS[key, "why"]
        target = BANK[BRIDGES[key]].speech
        focus = observe("What do you think of negative results?", opening,
                        {"route":"opinion500","retrieved":[BANK[key].id+":exact"]}, None)
        for phrase in ("Do go on.", "Go on.", "Tell me more."):
            move = propose(phrase, opening, focus, {opening})
            self.assertEqual(move.speech, reason)
            self.assertEqual(move.act, "why")
            follow = propose(phrase, reason, move.thread, {opening, reason})
            self.assertEqual(follow.speech, target)
            self.assertEqual(follow.act, "related")
        for phrase in ("He said do go on.", "Don't go on.", "Do go on. Where is Paris?", "Never mind."):
            self.assertIsNone(propose(phrase, opening, focus, {opening}))
        v = RecollectionVisit(Individual(), "polite-elaboration")
        first, _ = v.turn("What do you think of negative results?")
        second, trace = v.turn("Do go on.")
        self.assertEqual(first, opening)
        self.assertEqual(second, reason)
        self.assertEqual(trace["calls"], 0)
        third, trace = v.turn("Do go on.")
        self.assertEqual(third, target)
        self.assertEqual(trace["calls"], 0)
        print("POLITE_ELABORATION", repr(first), repr(second), repr(third), flush=True)

class LastTurnSceneTests(unittest.TestCase):
    def setUp(self):
        self.v = RecollectionVisit(Individual(), "visitor")

    def turn(self, raw, act=None):
        before = len(self.v.history)
        reply, trace = self.v.turn(raw)
        self.assertEqual(before + 1, len(self.v.history))
        self.assertEqual((raw, reply), self.v.history[-1])
        self.assertEqual(0, trace["calls"])
        self.assertIsNone(trace.get("recorded"))
        self.assertEqual(act, trace.get("thread_act"))
        return reply, trace

    def garden(self):
        self.turn("You should be an excellent gardener.")
        self.assertEqual((GARDEN, "plant", "plant_or_explanation"),
                         (self.v.public_thread.key, self.v.public_thread.referent,
                          self.v.public_thread.invited))

    def test_adjacent_continuation_and_referent_correction(self):
        self.garden()
        reply, trace = self.turn("Why did you change your mind?", "thread_explanation")
        self.assertIn("beneath the ground", reply)
        self.assertEqual("explanation", trace["thread_referent"])
        reply, _ = self.turn("Actually, I meant Henry's success.", "thread_correction")
        self.assertEqual(GRAPHS[HENRY]["opening"], reply)
        self.assertNotIn(GARDEN, [b.graph for b in self.v.graphs.suspended])
        reply, trace = self.turn("What bothered you about his success?", "thread_reason")
        self.assertIn("my assistance", reply)
        self.assertEqual("henry", trace["thread_referent"])
        self.assertIsNone(trace["thread_invited"])

    def test_clarify_and_resolve_either_referent(self):
        self.garden()
        reply, trace = self.turn("What became of that?", "thread_clarification")
        self.assertEqual(GARDEN_CLARIFICATION, reply)
        self.assertTrue(trace["thread_clarification"])
        self.assertEqual([], trace["covered"])
        self.assertEqual([0], trace["unhandled"])
        reply, _ = self.turn("The plant itself.", "thread_plant")
        self.assertIn("The plant recovered", reply)
        self.v = RecollectionVisit(Individual(), "visitor")
        self.garden()
        self.turn("What happened to it?", "thread_clarification")
        self.turn("Your theory.", "thread_explanation")

    def test_bare_person_correction_asks_before_inventing_a_connection(self):
        self.garden()
        self.turn("What changed your mind?", "thread_explanation")
        reply, trace = self.turn("No, I meant Henry.", "thread_clarification")
        self.assertEqual("Do you mean Henry's success as my pupil?", reply)
        self.assertEqual("confirm_subject", trace["thread_invited"])
        self.turn("Yes, exactly.", "thread_correction")
        self.assertEqual(HENRY, self.v.public_thread.key)

    def test_clarification_only_once_and_cannot_leak_to_another_visitor(self):
        self.garden()
        self.turn("What happened to it?", "thread_clarification")
        other = RecollectionVisit(Individual(), "another visitor")
        self.assertIsNone(other.turn("The plant.")[1].get("thread_act"))
        self.turn("What happened to it?")
        self.assertIsNone(self.v.public_thread)
        self.turn("The plant.")

    def test_named_switch_and_unrelated_new_topic_expire_old_invitation(self):
        self.turn("You must have resented Henry's success.")
        self.assertEqual(HENRY, self.v.public_thread.key)
        self.turn("Let's speak about the garden instead.", "thread_switch")
        self.assertEqual(GARDEN, self.v.public_thread.key)
        self.turn("Why did that bother you?")
        self.assertIsNone(self.v.public_thread)
        self.garden()
        self.turn("Do you have a favorite author?")
        self.assertIsNone(self.v.public_thread)
        self.turn("What changed your mind?")

    def test_guards_keep_precedence_and_unknown_referent_abstains(self):
        for text in ('"What changed your mind?"', "What changed your mind? Where is Paris?",
                     "No, I meant Theodor.", "You are my assistant.", "Never mind."):
            with self.subTest(text=text):
                self.v = RecollectionVisit(Individual(), "visitor")
                self.garden()
                self.turn(text)
                self.assertIsNone(self.v.public_thread)
        self.v = RecollectionVisit(Individual(), "visitor")
        self.garden()
        old = self.v.public_thread
        self.assertIsNone(propose_scene("What changed your mind?", "Different line.", old,
                                       (GARDEN, "root"), set(), set()))
        self.v._blocked.add(GRAPHS[HENRY]["topic"])
        self.turn("No, I meant Henry.")
        self.assertIsNone(self.v.public_thread)

    def test_exact_authored_edge_and_mode_switch_remain(self):
        self.garden()
        _, trace = self.turn("You killed her plant.")
        self.assertEqual("misunderstand", trace["graph_act"])
        self.v = RecollectionVisit(Individual(), "visitor")
        self.v.public_thread_continuity = False
        self.turn("You should be an excellent gardener.")
        self.assertIsNone(self.v.public_thread)
        self.turn("What changed your mind?")

    def test_evening_questions_and_variants(self):
        cases = (
            (GARDEN, "explanation", "beneath the ground", [
                "What made you rethink it?", "Why did you change your mind?",
                "What was wrong with your theory?"]),
            (GARDEN, "lesson", "living thing", [
                "What did you learn from her?", "What lesson did you learn?"]),
            (GARDEN, "loss", "No. We freed", ["Did it die?", "Did the plant perish?"]),
            (GARDEN, "plant", "The plant recovered", ["What happened to the plant?"]),
            (HENRY, "failure", "No. I would", [
                "Did you want him to fail?", "Were you hoping Henry would fail?"]),
            (HENRY, "admission", "good observations", [
                "Did you tell Henry?", "Did you tell him?"]),
            (HENRY, "reason", "my assistance", [
                "Did you want credit?", "Did you expect more credit?"]),
        )
        for key, act, fragment, questions in cases:
            for question in questions:
                with self.subTest(question=question):
                    self.v = RecollectionVisit(Individual(), "visitor")
                    self.turn(GRAPHS[key]["entry"][0])
                    reply, _ = self.turn(question, "thread_" + act)
                    self.assertIn(fragment, reply)

    def test_adjacent_second_questions(self):
        self.garden()
        self.turn("Did it die?", "thread_loss")
        self.turn("What made you rethink it?", "thread_explanation")
        self.turn("What about Henry?", "thread_switch")
        self.turn("Did you want him to fail?", "thread_failure")
        self.turn("Did you want credit?", "thread_reason")
        self.turn("Did you want credit?")

    def test_evening_rejects_false_matches(self):
        for key, question in (
            (GARDEN, "Did you want credit?"),
            (HENRY, "Did it die?"),
            (HENRY, "Did you not want him to fail?"),
            (HENRY, "Did you tell Henry about the weather?"),
            (GARDEN, "Did it die? Never mind, do you play music?"),
            (GARDEN, "What did you learn from her sister?"),
        ):
            with self.subTest(question=question):
                self.v = RecollectionVisit(Individual(), "visitor")
                self.turn(GRAPHS[key]["entry"][0])
                self.turn(question)

    def test_blocked_or_superseded_scene(self):
        self.garden()
        self.v._blocked.add(GRAPHS[GARDEN]["topic"])
        self.turn("Did it die?")
        self.v = RecollectionVisit(Individual(), "visitor")
        self.garden()
        self.turn("No, I meant Henry.", "thread_clarification")
        self.turn("Did it die?")

class GardenEvidenceTerminalTests(unittest.TestCase):
    OPEN = "You should be an excellent gardener."
    EVIDENCE = "The stone and the roots were there to be examined. Clara did so."

    def visit(self, pre):
        v = RecollectionVisit(Individual(), "visitor")
        for raw in pre:
            v.turn(raw)
        return v

    def test_adjacent_exact_evidence_reuse_and_closure(self):
        for prefix, q in (
            ([self.OPEN, "What became of the plant?", "Actually, I meant the explanation."], "What made you change your mind?"),
            ([self.OPEN, "What happened to it?", "Your theory."], "Why did you reconsider?"),
            ([self.OPEN, "You killed her plant.", "I still don't understand."], "What evidence changed your mind?"),
            ([self.OPEN, "What changed your mind?"], "What convinced you that your theory was wrong?"),
        ):
            with self.subTest(q=q):
                v = self.visit(prefix)
                reply, tr = v.turn(q)
                self.assertEqual(self.EVIDENCE, reply)
                self.assertEqual("thread_observed_evidence", tr["thread_act"])
                self.assertEqual("closed", tr["graph_node"])
                self.assertEqual((q, reply), v.history[-1])
                self.assertEqual(0, tr["calls"])
                self.assertIsNone(v.graphs.active)
                self.assertIn(GARDEN, v.graphs.closed)
                self.assertFalse(any(b.graph == GARDEN for b in v.graphs.suspended))
                self.assertNotEqual(self.EVIDENCE, v.turn(q)[0])

    def test_wrong_context_and_speaker_rejected(self):
        for ending in ('"What made you change your mind?"', "What made you change your mind? Where is Paris?",
                       "What made Henry change his mind?", "What evidence convinced Clara?"):
            v = self.visit([self.OPEN, "Why did you change your mind?"])
            self.assertNotEqual(self.EVIDENCE, v.turn(ending)[0])
        v = self.visit([self.OPEN, "Why did you change your mind?"])
        other = RecollectionVisit(v.individual if hasattr(v,"individual") else Individual(), "different visitor")
        self.assertNotEqual(self.EVIDENCE, other.turn("What made you change your mind?")[0])
        v.turn("Never mind.")
        self.assertNotEqual(self.EVIDENCE, v.turn("What made you change your mind?")[0])

    def test_mode_off_and_wrong_prior_delivery(self):
        v = self.visit([self.OPEN, "Why did you change your mind?"])
        old = v.public_thread
        self.assertIsNone(propose_scene("What made you change your mind?", "Not the actual explanation.", old,
                                       (GARDEN, "repair_deep"), set(), set()))
        v.public_thread_continuity = False
        self.assertNotEqual(self.EVIDENCE, v.turn("What made you change your mind?")[0])
