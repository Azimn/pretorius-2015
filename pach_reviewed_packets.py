"""Reviewed public repertoire recovery from the existing packet corpus.

Use full normalized utterances, never approximate keyword retrieval. Only
explicitly reviewed public packets are eligible. Followup requires the exact
spoken opening and its immediately preceding visitor trigger. Identity and
disclosure boundaries retain priority in the caller.
"""
from pathlib import Path
import json
from collections import defaultdict

REVIEWED = frozenset((
    "20261207-0929-friction-04", "20261207-0929-friction-05",
    "20261207-0929-friction-09", "20261207-0929-friction-12",
    "20261207-1031-observation-02", "20261207-1031-observation-04",
    "20261207-1031-observation-05", "20261207-1031-observation-06",
    "20261207-1031-observation-09", "20261207-1031-observation-10",
    "20261207-1031-observation-12",
    "20261207-1133-domestic-05", "20261207-1133-domestic-06",
    "20261207-1133-domestic-08", "20261207-1133-domestic-09",
    "20261207-1133-domestic-10",
    "20261207-1229-relations-02", "20261207-1229-relations-07",
    "20261207-1229-relations-08", "20261207-1229-relations-09",
    "20261207-1427-convictions-01", "20261207-1427-convictions-02",
    "20261207-1427-convictions-03", "20261207-1427-convictions-04",
    "20261207-1427-convictions-06", "20261207-1427-convictions-07",
    "20261207-1427-convictions-08", "20261207-1427-convictions-09",
    "20261207-1427-convictions-11", "20261207-1427-convictions-12",
))

def normalize(text):
    # Deliberately do not discard clause or negation content.
    return " ".join(text.casefold().replace("’", "'").strip().rstrip("?.!").split())

ROWS = {}
INDEX = defaultdict(set)
for path in sorted((Path(__file__).resolve().parent / "authored/unified/hourly").glob("*.jsonl")):
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["id"] not in REVIEWED:
            continue
        if row["id"] in ROWS:
            raise ValueError("duplicate packet ID")
        ROWS[row["id"]] = row
        for cue in row["triggers"]:
            INDEX[normalize(cue)].add(row["id"])
if set(ROWS) != REVIEWED:
    raise ValueError("reviewed packet missing")

def packet_reply(raw, previous_input, previous_reply, recent):
    body = normalize(raw)
    previous_ids = INDEX.get(normalize(previous_input), set())
    for ident in previous_ids:
        row = ROWS[ident]
        if previous_reply in row["replies"] and body == normalize(row["followup"]["visitor"]):
            line = row["followup"]["reply"]
            if line not in recent:
                return ("packet:" + ident + ":follow", "public", line)
    hits = INDEX.get(body, set())
    if len(hits) != 1:
        return None
    ident = next(iter(hits))
    row = ROWS[ident]
    line = next((s for s in row["replies"] if s not in recent), None)
    return ("packet:" + ident + ":opening", "public", line) if line else None
