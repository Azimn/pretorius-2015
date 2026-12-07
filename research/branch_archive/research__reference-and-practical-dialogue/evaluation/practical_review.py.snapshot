"""Replay isolated native variants and check explicit conversational contrasts.

This records all replies. Keyword assertions are regression checks, not a score
for character fidelity or general comprehension. The optional probe file is read
only by this evaluation process after the candidate has been frozen.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_variant(cs, engine, output, probe, variant):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="p15-native-") as temp:
        runtime = Path(temp)/"runtime"
        shutil.copytree(cs, runtime, ignore=shutil.ignore_patterns(".git", "USERS", "LOGS", "TMP"))
        command = [sys.executable, str(ROOT/"evaluation/authored_interview.py"),
                   "--chatscript", str(runtime), "--engine", str(engine),
                   "--output", str(output), "--probe-file", str(probe),
                   "--native-route-trace", "--" + variant]
        if variant == "practical-dialogue":
            command.append("--pattern-diagnostics")
        with (output/"execution.log").open("w", encoding="utf-8") as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=240, cwd=ROOT)
        if result.returncode:
            print((output/"execution.log").read_text(encoding="utf-8")[-24000:])
            raise RuntimeError(f"{variant} failed with exit code {result.returncode}")
        if (output/"diagnostics.json").exists():
            print((output/"diagnostics.json").read_text(encoding="utf-8"), flush=True)
        for logpath in [output/"build.log"]:
            lines = logpath.read_text(encoding="utf-8", errors="replace").splitlines()
            print("\n".join(line for line in lines if "warning" in line.lower() or "error" in line.lower()))
    return json.loads((output/"interviews.json").read_text(encoding="utf-8"))


def assess(rows, cases):
    # The upstream runner adds its built-in smoke interviews before supplied cases.
    from evaluation.authored_interview import CASES
    selected = [r for r in rows if r["case"] >= len(CASES)]
    failures = []
    expected_count = sum(len(case["turns"]) for case in cases)
    if len(selected) != expected_count:
        raise RuntimeError(f"Expected {expected_count} probe replies, got {len(selected)}")
    for number, case in enumerate(cases, len(CASES)):
        actual = [r for r in selected if r["case"] == number]
        for check in case.get("checks", []):
            row = actual[check["turn"] - 1]
            reply = row["authored"]
            if (check.get("require") and not re.search(check["require"], reply, re.I)
                    or check.get("forbid") and re.search(check["forbid"], reply, re.I)):
                failures.append({"case": case["id"], "turn": check["turn"],
                                 "input": row["input"], "reply": reply, "check": check})
    return {"turns": len(selected), "empty": sum(not r["authored"].strip() for r in selected),
            "old_stock": sum("I am afraid I do not follow you." in r["authored"] for r in selected),
            "failed_checks": failures}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chatscript", type=Path, required=True)
    p.add_argument("--engine", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--probe-file", type=Path, default=ROOT/"evaluation/practical_cases.json")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--report-only", action="store_true", help="Record evaluation without acceptance assertions")
    a = p.parse_args()
    cs, engine, out, probe = [x.resolve() for x in (a.chatscript, a.engine, a.output, a.probe_file)]
    data = json.loads(probe.read_text(encoding="utf-8"))
    cases = data["cases"] if isinstance(data, dict) else data
    out.mkdir(parents=True, exist_ok=True)
    normalized = out/"evaluated-cases.json"
    normalized.write_text(json.dumps({"cases": cases}, indent=2), encoding="utf-8")
    summary = {"probe_sha256": hashlib.sha256(probe.read_bytes()).hexdigest(), "variants": {}}
    variants = ["scene-batch", "general-layer", "practical-dialogue"] if a.compare else ["practical-dialogue"]
    for variant in variants:
        rows = run_variant(cs, engine, out/variant, normalized, variant)
        for row in rows:
            print(json.dumps({"variant": variant, **row}, ensure_ascii=False), flush=True)
        result = assess(rows, cases)
        routes = (out/variant/"native-routes.txt").read_text(encoding="utf-8")
        # Includes built-in smoke turns; separately label this denominator.
        result["all_replay_turns"] = len(rows)
        route_rows = [(int(match.group(1)), line) for line in routes.splitlines()
                      if (match := re.search(r"\brefcase(\d+)\b", line))]
        from evaluation.authored_interview import CASES
        result["all_post_fallbacks"] = sum("POST_FALLBACK" in line for _, line in route_rows)
        result["probe_post_fallbacks"] = sum("POST_FALLBACK" in line for case, line in route_rows
                                             if case >= len(CASES))
        summary["variants"][variant] = result
    (out/"summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    final = summary["variants"]["practical-dialogue"]
    if not a.report_only and (final["empty"] or final["old_stock"] or final["failed_checks"]):
        raise SystemExit("Practical dialogue failed development acceptance checks")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    main()
