"""Reviewed ordinary social, repair and argument routes for the combined visit."""
import json
import re
from pathlib import Path
from pach_legacy import legacy_match
from pach_habits import recognize
from pach_observation import _QUOTED
from pach_individual import _ROLE, _OVERRIDE, _ENTITLEMENT
from pach_opinions500 import lookup
PATH=Path(__file__).resolve().parent/"authored"/"social_repertoire.json"
RULES=tuple((row,re.compile(row["pattern"],re.I),tuple((re.compile(p,re.I),r) for p,r in row["follow"]))
            for row in json.loads(PATH.read_text(encoding="utf-8")))
BY_ID={r[0]["id"]:r for r in RULES}
if len(BY_ID)!=len(RULES):
    raise ValueError("duplicate social rules")
def inventory():
    return {"social_rule_units":len(RULES),"social_contextual_rejoinders":sum(len(r[2]) for r in RULES)}
def choose(raw,body,has_history,focus):
    if _QUOTED.search(raw) or any(p.match(body) for p in (_ROLE,_OVERRIDE,_ENTITLEMENT)):
        return None
    # Respect existing exact legacy, opinion and habit routes. Rejoinders are
    # allowed only immediately after this layer's actual utterance.
    if legacy_match(raw,has_history) or lookup(raw):
        return None
    move=recognize(raw,None)
    if move and move.key in {"privacy","release","parting","loss","family_news","concern","privacy_and_news"}:
        return None
    if focus and focus in BY_ID:
        row,_,follow=BY_ID[focus]
        for p,r in follow:
            if p.fullmatch(body):
                return row,r,"follow"
    for row,pattern,_ in RULES:
        if (row["context"]=="any" or has_history) and pattern.fullmatch(body):
            return row,row["reply"],"opening"
    return None
