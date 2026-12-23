"""Offline JSON-lines transport for a trusted local MINIMUS host."""
import json
import sys

from minimus_expression import Expression


def dispatch(host, request):
    if not isinstance(request, dict):
        raise ValueError("request must be an object")
    participant = request.get("participant")
    if (not isinstance(participant, str) or not participant.strip()
            or participant.strip() != participant or len(participant) > 128):
        raise ValueError("invalid participant")
    op = request.get("op")
    if op == "close":
        if set(request) != {"op", "participant"}:
            raise ValueError("invalid close request")
        host.close(participant)
        return {"version": 1, "participant": participant, "closed": True}
    if op != "turn" or set(request) - {"op", "participant", "text", "previous"}:
        raise ValueError("invalid turn request")
    return host.turn(participant, request.get("text"), request.get("previous"))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def serve(source, sink):
    host = Expression()
    for line in source:
        try:
            request = json.loads(line, object_pairs_hook=unique_object)
            reply = {"ok": True, **dispatch(host, request)}
        except (ValueError, TypeError):
            reply = {"ok": False, "error": "invalid_request"}
        sink.write(json.dumps(reply, ensure_ascii=True) + "\n")
        sink.flush()


if __name__ == "__main__":
    serve(sys.stdin, sys.stdout)
