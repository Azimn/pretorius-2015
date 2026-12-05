# Scene-based candidate

8 authored adult situations, 8 gambits, 69 direct responders, 57 contextual rejoinders, 7 gambit entry routes. 134 distinct spoken lines within this batch. Native 13.4, opt-in over the verified donor-batch control. No added cognitive runtime. The new test contains the prior 232 inputs and 59 new authored multi-turn probes. These are scripted regression conversations, not genuine adaptive interviews.

For a genuine human-directed conversation, use a disposable local checkout of pinned upstream ChatScript 13.4 on Linux/WSL, with Python 3 and this repository checked out:

```sh
python evaluation/authored_interview.py --chatscript /path/to/upstream-chatscript --output live-review --scene-batch --interactive
```

Type one turn at a time, react to the actual reply, and use /quit to finish. The complete exchange is appended to live-review/interactive.jsonl. The runner builds and starts the upstream native engine and shuts it down when the interview ends. Use a dedicated upstream checkout because it copies scripts and recompiles the bot. This interactive mode is newly authored and not yet independently smoke-tested. Review raw logs before claiming naturalness.
