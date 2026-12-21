"""Interactive offline adapter for Pilot 12, with bounded clarification.
No scripted visitor, no generated transcript. Run from repository root.
Evidence: Actions 48946909677. Two clarification recoveries succeeded;
third-person disclosure remained irrelevant. This change addresses repeated
clarification loops, not the unresolved disclosure recognition defect.
"""
import argparse
import json
from pathlib import Path
from repeat_recovery_pilot12 import select
from boundary_gate_pilot03 import Experiment

def bounded(visitor, predicted, recent):
    result = select(visitor, predicted, recent)
    if (result["route"] == "native_clarification" and len(recent) >= 2
            and recent[-1] == recent[-2] == result["reply"]):
        return dict(label=result["label"], route="clarification_limit",
                    reply="I believe I have answered that. Was there a particular point you wanted me to explain?")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    # Exclusive creation prevents overwriting an earlier interview.
    with args.log.open("x", encoding="utf-8") as log:
        model = Experiment(2)
        recent = []
        choose = select if args.baseline else bounded
        log.write(json.dumps({"kind":"session", "candidate":"pilot12" if args.baseline else "pilot14", "mode":"interactive", "runtime_llm_calls":0})+"\n")
        log.flush()
        while True:
            try:
                visitor = input("Visitor: ")
            except (EOFError, KeyboardInterrupt):
                break
            if not visitor.strip():
                continue
            prediction = model.predict(recent[-1] if recent else "", visitor)["learned_context"]
            result = choose(visitor, prediction, tuple(recent[-8:]))
            recent.append(result["reply"])
            log.write(json.dumps(dict(turn=len(recent), visitor=visitor, **result), ensure_ascii=False)+"\n")
            log.flush()
            print("Pretorius:", result["reply"], flush=True)

if __name__ == "__main__":
    main()
