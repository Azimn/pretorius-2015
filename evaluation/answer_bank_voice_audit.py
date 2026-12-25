"""Screen recorded authored speech for editorial candidates, not fidelity scores.

The archived inventory is immutable evidence. Active JSON speech, opinion cards
and probable Python literals are scanned separately, since the runtime has
grown beyond that inventory. Literal extraction is deliberately an approximation:
computed utterances and indirect retrieval need separate conversational tests.
"""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
KEYS = {
    "reply", "replies", "opening", "openings", "detail", "private", "resume",
    "introduction", "reason", "pushback", "concession", "closer", "fact",
    "fact_alt", "develop", "opinion", "invite", "interest", "challenge", "ending",
}
PAIRS = {"follow", "rejoinders", "direct"}
RULES = {
    "assistant_register": re.compile(r"\b(?:as an ai|language model|happy to help|how can i help|let me know if|i appreciate your feedback|i apologize for the inconvenience)\b", re.I),
    "generic_repair": re.compile(r"^(?:which part do you want my opinion on|what is it you want to find out|put the difficulty to me plainly|could you clarify|please elaborate)\b", re.I),
    "repeated_formal_opening": re.compile(r"^(?:indeed|certainly|quite|very well|precisely|a most|an excellent)\b", re.I),
    "long_turn": None,
}


def json_speech(value, path="", selected=False):
    if isinstance(value, str):
        if selected:
            yield path, value
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from json_speech(item, f"{path}/{i}", selected)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key in PAIRS and isinstance(item, list):
                for i, pair in enumerate(item):
                    if isinstance(pair, list) and len(pair) == 2:
                        yield from json_speech(pair[1], f"{path}/{key}/{i}/1", True)
            else:
                yield from json_speech(item, f"{path}/{key}", key in KEYS)


def candidates():
    archive = ROOT / "authored/unified/master-utterances.jsonl"
    for line in archive.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        yield "archive", str(archive.relative_to(ROOT)), row["id"], row["text"]
    for source in sorted((ROOT / "authored").glob("*.json")):
        for path, speech in json_speech(json.loads(source.read_text(encoding="utf-8"))):
            yield "active_json", str(source.relative_to(ROOT)), path, speech
    opinions = ROOT / "authored/opinions500"
    for source in sorted([*opinions.glob("0*.txt"), opinions / "rejoinders.tsv"]):
        for i, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
            if line and not line.startswith("#") and "|" in line:
                yield "active_opinion", str(source.relative_to(ROOT)), str(i), line.rsplit("|", 1)[1]
    for source in sorted(ROOT.glob("pach*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        for node in sorted(ast.walk(tree), key=lambda n: (getattr(n, "lineno", 0), getattr(n, "col_offset", 0))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if "\n" not in value and re.match(r"[A-Z]", value) and re.search(r"[.!?]$", value) and len(value.split()) >= 3:
                    yield "python_literal_candidate", source.name, f"{node.lineno}:{node.col_offset}", value


def audit():
    scopes = Counter()
    flagged = Counter()
    sources = Counter()
    openings = Counter()
    rows = []
    for scope, source, locator, speech in candidates():
        scopes[scope] += 1
        sources[source] += 1
        flags = [name for name, pattern in RULES.items()
                 if (pattern.search(speech) if pattern else len(speech.split()) > 65)]
        for flag in flags:
            flagged[f"{scope}:{flag}"] += 1
        if scope != "archive" and "repeated_formal_opening" in flags:
            openings[speech.split()[0].strip(".,!?").lower()] += 1
        rows.append({"scope": scope, "source": source, "locator": locator,
                     "sha256": hashlib.sha256(speech.encode()).hexdigest(), "flags": flags})
    return {"scopes": dict(scopes), "sources": dict(sources), "flags": dict(flagged),
            "active_formal_openings": dict(openings), "screened_rows_sha256": hashlib.sha256(
                json.dumps(rows, sort_keys=True, ensure_ascii=False).encode()).hexdigest()}, rows


if __name__ == "__main__":
    import sys
    report, rows = audit()
    if "--rows" in sys.argv:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False, sort_keys=True))
    else:
        print(json.dumps(report, indent=2, sort_keys=True))
