"""Host-side receipt ownership for the existing JSON-lines Expression seam.

The exchange callback sends one request and returns its decoded response.
Delivery must succeed before the receipt becomes eligible for reuse.
An explicit False rejects delivery; None remains compatible with legacy sinks.
No authentication, persistence or rollback is implied.
"""


class ExpressionClient:
    def __init__(self, exchange, deliver):
        self.exchange = exchange
        self.deliver = deliver
        self.receipts = {}
        self.uncertain = set()

    def close(self, participant):
        self.receipts.pop(participant, None)
        self.uncertain.add(participant)
        result = self.exchange(dict(op="close", participant=participant))
        if not (result.get("ok") is True and result.get("closed") is True
                and result.get("participant") == participant):
            raise RuntimeError("closure not confirmed")
        self.uncertain.discard(participant)

    def turn(self, participant, text):
        if participant in self.uncertain:
            self.close(participant)
        request = dict(op="turn", participant=participant, text=text)
        if participant in self.receipts:
            request["previous"] = self.receipts[participant]
        try:
            result = self.exchange(request)
            if result.get("ok") is not True:
                raise RuntimeError("turn rejected")
            if (result.get("participant") != participant
                    or type(result.get("version")) is not int
                    or result.get("version") != 1
                    or not isinstance(result.get("speech"), str)
                    or not result["speech"].strip()
                    or result.get("receipt") == request.get("previous")
                    or not isinstance(result.get("receipt"), str)
                    or not result["receipt"]):
                raise RuntimeError("invalid turn response")
            if self.deliver(participant, result["speech"]) is False:
                raise RuntimeError("speech delivery rejected")
        except Exception:
            try:
                self.close(participant)
            except Exception:
                # Preserve the original failure; remote closure is uncertain.
                # The host must reconnect or explicitly close before retrying.
                pass
            raise
        self.receipts[participant] = result["receipt"]
        return result
