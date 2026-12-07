"""Build a Pretorius variant in a ChatScript checkout, serve it, replay conversations.
usage: harness.py VARIANT_DIR CONV.json OUT.jsonl
VARIANT_DIR holds control.top plus any .top files listed in files.txt (one per line, build order).
"""
import json, shutil, subprocess, sys, time, uuid
from pathlib import Path
import os
ROOT = Path(os.environ.get("P2015_ROOT", Path(__file__).resolve().parent.parent)); CS = Path(os.environ.get("P2015_CS", "/home/claude/cs"))
sys.path.insert(0, str(ROOT))
from native_bridge import volley
def build(variant: Path):
    raw = CS/"RAWDATA"/"PRETORIUSREF"
    shutil.rmtree(CS/"RAWDATA"/"PRETORIUSREF", ignore_errors=True)
    shutil.copytree(ROOT/"authored/dialogue/RAWDATA/PRETORIUSREF", raw)
    d = ROOT/"authored/dialogue"
    shutil.copy2(d/"donors/batch01.top", raw/"batch01.top")
    shutil.copy2(d/"scenes/scenes.top", raw/"scenes.top")
    shutil.copy2(d/"scenes/control.top", raw/"control.top")
    files = ["scenes.top","batch01.top","preferences.top","semantic.top","control.top","topics.top"]
    if variant:
        for f in variant.glob("*.top"): shutil.copy2(f, raw/f.name)
        fl = variant/"files.txt"
        if fl.exists(): files = [x.strip() for x in fl.read_text().split() if x.strip()]
    text = "".join(f"RAWDATA/PRETORIUSREF/{f}\n" for f in files)
    for b in (CS, CS/"RAWDATA"): (b/"filesPretoriusRef.txt").write_text(text)
    m = CS/"TOPIC"/"BUILD1"/"map1.txt"
    if m.exists(): m.unlink()
    r = subprocess.run([str(CS/"BINARIES/LinuxChatScript64"), f"root={CS}", "local", "userlogging=file",
        f"buildfiles={CS/'RAWDATA'}", "build1=filesPretoriusRef.txt"], cwd=CS, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    errs = [l for l in out.splitlines() if "ERROR" in l.upper() or "WARNING" in l.upper()]
    return r.returncode, errs[:25]
def run(convs, outpath, port=1031):
    log = open("/tmp/cs-server.log", "w")
    proc = subprocess.Popen([str(CS/"BINARIES/LinuxChatScript64"), f"port={port}", "interface=127.0.0.1", "nodebug"],
        cwd=CS, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    try:
        for i in range(80):
            try:
                if volley(port, "health", "pretoriusref", "", timeout=2): break
            except OSError: time.sleep(.25)
        rows = []
        with open(outpath, "w") as fh:
            for c in convs:
                u = "t" + uuid.uuid4().hex[:10]
                op = volley(port, u, "pretoriusref", "")
                for k, line in enumerate(c["turns"], 1):
                    rep = volley(port, u, "pretoriusref", line)
                    row = {"conv": c["id"], "turn": k, "in": line, "out": rep}
                    fh.write(json.dumps(row) + "\n"); rows.append(row)
        return rows
    finally:
        proc.terminate()
        try: proc.wait(timeout=8)
        except subprocess.TimeoutExpired: proc.kill()
if __name__ == "__main__":
    variant = Path(sys.argv[1]) if sys.argv[1] != "-" else None
    rc, errs = build(variant); print("build rc", rc); print("\n".join(errs))
    convs = json.load(open(sys.argv[2]))
    rows = run(convs, sys.argv[3])
    fb = sum("do not follow you" in r["out"] for r in rows)
    for r in rows: print(f'[{r["conv"]}.{r["turn"]}] V: {r["in"]}\n        P: {r["out"]}')
    print(f"\nfallback {fb}/{len(rows)}")
