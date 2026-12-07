"""Count declarations only. Do not print or redistribute donor dialogue."""
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET

root = Path(sys.argv[1])
scopes = {
    "Anna-0.7.0": ("Anna", "anna_brain", ".aiml"),
    "ALICE-1": ("aiml-en-us-foundation-alice", "", ".aiml"),
    "ALICE2": ("program-ab", "bots/alice2/aiml", ".aiml"),
    "SUPER": ("program-ab", "bots/super/aiml", ".aiml"),
    "Rosie": ("rosie", "lib/aiml", ".aiml"),
    "Free-AIML": ("Free-AIML", "", ".aiml"),
    "Square-Bear-pack": ("AIML_Sets", "aiml_sets/mitsuku", ".aiml"),
    "RiveScript-example": ("rivescript-python", "eg/brain", ".rive"),
    "Aiden": ("aiden", "", ".rive"),
    "Aiden-early": ("graveyard", "Aiden/brain", ".rs"),
}
for name in ["standard", "cody", "casey", "chaos", "Alice"]:
    scopes["Alpha-"+name] = ("graveyard", "Leviathan/replies/alpha/"+name, ".cba")
for bot in ("Leviathan", "Juggernaut"):
    for name in ["standard", "cody"]:
        scopes[f"{bot}-ChaosML-{name}"] = ("graveyard",f"{bot}/replies/cml/{name}",".cml")

w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(("bank","pin","path","declarations","context_markers","redirects","load_error"))
for bank,(repo,sub,ext) in scopes.items():
    checkout = root/repo
    if repo=="Anna":
        pin="sha256:9ad59dc97dc0f871dc48ae2bbdebecaebd02c5f48fa4412bb053af00abf5f1be"
    else:
        pin = subprocess.check_output(["git","-C",checkout,"rev-parse","HEAD"],text=True).strip()
    for p in sorted((checkout/sub).rglob("*"+ext)):
        body = p.read_text(encoding="utf-8-sig",errors="replace")
        error = ""
        if ext == ".aiml":
            try:
                cats = list(ET.parse(p).iter("category"))
                counts = (len(cats),sum(c.find("that") is not None for c in cats),
                          sum(any(x.tag in {"srai", "sr"} for x in c.iter()) for c in cats))
            except ET.ParseError as e:
                counts = (len(re.findall(r"<category\b",body,re.I)),0,0)
                error = "lexical count only: "+str(e)
        elif ext == ".cml":
            counts = tuple(len(re.findall(s,body,re.I|re.M)) for s in
                           (r"^\s*<category\b",r"^\s*that\s*:",r"^\s*(?:redirect|goto)\s*:"))
        else:
            counts = tuple(len(re.findall(s,body,re.M)) for s in
                           (r"^[ \t]*\+\s",r"^[ \t]*[&%]\s",r"^[ \t]*@\s"))
        w.writerow((bank,pin,p.relative_to(checkout),*counts,error))
