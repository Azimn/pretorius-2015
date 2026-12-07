"""Session-local, optional initiative over the verified access candidate."""
from pach_conversation_access import normal
from pach_identity_boundary import inspect as inspect_identity
from pach_observation import _QUOTED
from pach_initiative_cards import BY_TRIGGER, continuation

class InitiativeMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initiative_pending = None
        self.initiative_used = set()
        self.initiative_last = -3

    def turn(self, text):
        raw = text.strip()
        pending, self.initiative_pending = self.initiative_pending, None
        reply, trace = super().turn(text)
        if trace.get("calls") != 0 or not self.history or self.history[-1] != (raw, reply):
            return reply, trace
        if inspect_identity(raw) or _QUOTED.search(raw):
            return reply, trace

        # A pending offer lives for exactly one visitor turn. Never replace
        # a successful answer, boundary, disclosure, or substantive objection.
        if pending and trace.get("route") == "repair":
            card, stage = pending
            spoken = continuation(card, stage, normal(raw))
            recent = {line for _, line in self.history[-7:-1]}
            if spoken and spoken not in recent:
                self.history[-1] = (raw, spoken)
                self.access_focus = card[2]
                self.access_repairs = 0
                if stage == 1:
                    self.initiative_pending = (card, 2)
                trace.update(route="conversation_initiative", superseded_route="repair",
                             reason="continuation of a spoken observation",
                             retrieved=["initiative:" + card[0] + ":" + str(stage)],
                             initiative_stage=stage, initiative_card=card[0])
                return spoken, trace

        # Only augment a specific successful public access answer. No
        # unsolicited sensitive anecdotes, no piling questions upon questions,
        # no initiative on a generic repair. At most one offer per three turns.
        if trace.get("route") != "conversation_access" or "?" in reply or len(reply) > 230:
            return reply, trace
        if len(self.history) - self.initiative_last < 3:
            return reply, trace
        for ident in trace.get("retrieved", []):
            if not ident.startswith("access:"):
                continue
            card = BY_TRIGGER.get(ident.removeprefix("access:"))
            if not card or card[0] in self.initiative_used or card[3] in reply:
                continue
            spoken = reply.rstrip() + " " + card[3]
            if len(spoken) > 340:
                continue
            self.initiative_used.add(card[0])
            self.initiative_last = len(self.history)
            self.initiative_pending = (card, 1)
            self.history[-1] = (raw, spoken)
            trace.update(initiative_offer=card[0], initiative_stage=0,
                         initiative_source="original authored observation")
            return spoken, trace
        return reply, trace
