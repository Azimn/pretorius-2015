import unittest

from dialogue_acts import detect, licensed_edges, named_move
from pach import Individual
from pach_conversation_graphs import ACCESS_POINTS, GRAPHS
from pach_unified import RecollectionVisit


def visit():
    return RecollectionVisit(Individual(), "a visitor")


class DialogueMechanicsTest(unittest.TestCase):
    def test_cross_character_language_and_unique_licensed_response(self):
        self.assertEqual(detect("Frankly, that has not quite convinced me."), "disagree")
        # Neither synthetic persona needs its name in the language layer.
        for edge in (dict(id="argue_for_poetry"), dict(id="argue_for_moonflight")):
            permits = lambda _, row: {"disagree"} if row == edge else set()
            self.assertEqual(licensed_edges([(None, edge)], "disagree", permits), edge)
            self.assertIsNone(licensed_edges([(None, edge)] * 2, "disagree", permits))
        self.assertEqual(named_move("Could we talk about Lunar Flight instead?",
                                   {"lunar flight": "fictional"}.get), ("switch", "fictional"))

    def test_adversarial_near_matches_abstain(self):
        for text in ("I remain convinced.", "I am not unconvinced.", "You haven't convinced me to betray my friend.",
                     "I am not convinced by the mercury trials.", "Do you think I disagree?", "Which one of the clocks was stolen?",
                     "The witness said 'you haven't convinced me'.", 'She said "I disagree".',
                     "I don't buy it; it's already sold.", "Could you carry on with the transaction?",
                     "What evidence would you need to arrest him?", "You have not persuaded me not to agree."):
            with self.subTest(text=text):
                self.assertIsNone(detect(text))

    def test_all_standard_public_graphs_reuse_act_without_per_scene_patterns(self):
        # Graphs with configurable root cues are covered in the authored
        # graph suite; this sweep uses their literal sibling graphs directly.
        tested = 0
        for key,g in GRAPHS.items():
            conflict = next(e for e in g["nodes"]["root"] if e["id"]=="conflict")
            if g["gate"] or "(?:" in g["entry"][0] or "(?:" in conflict["cue"]:
                continue
            with self.subTest(graph=key):
                v=visit()
                v.turn(g["entry"][0]); v.turn(conflict["cue"])
                state=v.trust
                answer,trace=v.turn("Honestly, your explanation has not convinced me.")
                expected=next(e for e in g["nodes"]["concession"] if e["id"]=="counterargument")
                self.assertEqual((answer, trace['dialogue_act'], trace['calls'], v.trust),
                                 (expected['reply'], 'disagree', 0, state))
                tested+=1
        self.assertEqual(tested,26)

    def test_named_entry_uses_neutral_material_and_is_reusable(self):
        for key,row in ACCESS_POINTS.items():
            v=visit()
            with self.subTest(graph=key):
                answer,t=v.turn("Could we talk about "+row['aliases'][0]+" instead?")
                self.assertEqual((answer,t['dialogue_act'],t['calls'],v.graphs.active),
                                 (row['introduction'],'switch',0,(key,'root')))
                self.assertNotEqual(answer,GRAPHS[key]['opening'])

    def test_interruption_named_correction_reprise_and_withheld(self):
        v=visit()
        v.turn("A photograph cannot lie.")
        _,t=v.turn("Could we pause a second?")
        self.assertEqual(t['graph_act'],'paused')
        v.turn("May I sit down?")
        v.turn("Could we talk about your chipped cup?")
        _,t=v.turn("No, I meant photographs.")
        self.assertEqual((t['dialogue_act'], t['dialogue_method'],v.graphs.active),
                         ('correction','exact parked label',('photo_frame','root')))
        v.turn("Never mind.")
        _,t=v.turn("Could we talk about photographs?")
        self.assertNotIn('dialogue_act',t)
        self.assertIsNone(v.graphs.active)

    def test_completed_public_thread_can_reenter_but_never_private(self):
        v=visit()
        for text in ("A machine is always more reliable than a person.", "Machines don't have prejudices.",
                     "Honestly, you have not convinced me.", "What might convince you otherwise?"):
            v.turn(text)
        self.assertIn('clock_reliability',v.graphs.closed)
        _,t=v.turn("Could we return to the clock?")
        self.assertEqual((t['dialogue_act'],v.graphs.active),('return',('clock_reliability','root')))
        v.turn("Never mind.")
        for q in ("Could we return to the clock?", "Could we talk about Jolivet's company?"):
            _,t=v.turn(q)
            self.assertNotIn('dialogue_act',t)

    def test_disagreement_without_object_asks_once_does_not_answer(self):
        v=visit()
        v.turn("A photograph cannot lie.")
        reply,t=v.turn("That hasn't convinced me.")
        self.assertTrue(reply.endswith('?'))
        self.assertEqual((t['covered'],t['unhandled']), ([],[0]))
        _,t=v.turn("That hasn't convinced me.")
        self.assertNotEqual(t.get('graph_act'),'rejoin_clarify')

    def test_no_stale_act_after_unrelated_turn_or_replaced_speech(self):
        for replaces in (True,False):
            v=visit()
            v.turn("A photograph cannot lie.")
            v.turn("A camera is more reliable than memory.")
            if replaces:
                v.history[-1]=(v.history[-1][0],"Some other output.")
            else:
                v.turn("Do you have a favorite author?")
            _,t=v.turn("Frankly, your argument has not persuaded me.")
            self.assertNotIn('dialogue_act',t)

    def test_disablement_and_reuse_of_public_opinion(self):
        text="How did you reach that conclusion?"
        for enabled in (False, True):
            v=visit()
            v.general_public_rejoinders=enabled
            v.turn("What are your views regarding mistaking precision for accuracy?")
            _,t=v.turn(text)
            self.assertEqual(t.get('dialogue_method'),"licensed authored card" if enabled else None)
