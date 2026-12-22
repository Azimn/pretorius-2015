"""Single-threaded JSON boundary for a trusted local Expression host."""
from secrets import token_hex
from pach import Individual
from pach_unified import RecollectionVisit


class Expression:
    def __init__(self, individual=None):
        self.brain = individual if individual is not None else Individual()
        self._sessions = {}

    def close(self, participant):
        self._sessions.pop(participant, None)

    def turn(self, participant, text, previous=None):
        """Echo the last receipt only after delivering its exact speech."""
        if (not isinstance(participant, str) or not participant.strip()
                or participant.strip() != participant or len(participant) > 128
                or not isinstance(text, str) or not 1 <= len(text.strip()) <= 1200):
            raise ValueError("invalid participant or input")
        visit, expected = self._sessions.get(participant, (None, None))
        if previous != expected:
            raise ValueError("missing, stale or foreign delivery receipt")
        if visit is None:
            visit = RecollectionVisit(self.brain, participant)
        # Fail closed if the engine raises after mutating visit state.
        self.close(participant)
        speech, trace = visit.turn(text.strip())
        if not visit.history or visit.history[-1] != (text.strip(), speech):
            raise RuntimeError("unconfirmed dialogue history")
        receipt = token_hex(16)
        self._sessions[participant] = visit, receipt
        return dict(version=1, participant=participant, receipt=receipt,
                    speech=speech, route=trace.get("route"),
                    edge=trace.get("reachability_edge"),
                    entry=trace.get("reachable_entry"),
                    blocked=trace.get("blocked_contextual"),
                    calls=trace.get("calls"),
                    retrieved=trace.get("retrieved"),
                    recorded=trace.get("recorded"))
