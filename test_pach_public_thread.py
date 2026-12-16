import unittest
from pach import Individual
from pach_unified import RecollectionVisit
from pach_public_thread import observe, propose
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
