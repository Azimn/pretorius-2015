"""Compare tagged follow-up visits through the native-plus-foreground CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evaluation/evidence/2026-12-05-followups/frozen-visits.json"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chatscript", type=Path, required=True, help="Disposable ChatScript checkout")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--port", type=int, default=1046)
    args = p.parse_args()
    visits = json.loads(CASES.read_text(encoding="utf-8"))["visits"]
    results = []
    with TemporaryDirectory(prefix="pretorius-followup-") as tmp:
        for mode in ("control", "followups"):
            for visit in visits:
                dst = Path(tmp) / mode / visit["id"]
                command = [sys.executable, str(ROOT / "evaluation/authored_interview.py"),
                           "--chatscript", str(args.chatscript.resolve()), "--output", str(dst),
                           "--general-layer", "--interactive", "--proposition-visit",
                           "--idle-seconds", "0", "--port", str(args.port)]
                if mode == "followups":
                    command += ["--visitor-followups"]
                inputs = "\n".join([q for q, _ in visit["turns"]] + ["/quit", ""])
                completed = subprocess.run(command, input=inputs, cwd=ROOT, text=True,
                                           encoding="utf-8", stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, timeout=120)
                if completed.returncode:
                    raise RuntimeError(completed.stdout)
                lines = (dst / "proposition-visit.jsonl").read_text(encoding="utf-8").splitlines()
                rows = [json.loads(line) for line in lines]
                rows = [row for row in rows if row["input"] is not None]
                assert [row["input"] for row in rows] == [q for q, _ in visit["turns"]]
                for row, (_, expected) in zip(rows, visit["turns"]):
                    del row["elapsed_seconds"]
                    results.append(dict(mode=mode, visit=visit["id"], expected=expected, **row))
    args.output.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in results) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
