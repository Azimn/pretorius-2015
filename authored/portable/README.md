# Portable RiveScript control

Uses the upstream RiveScript Python interpreter 1.15.0, pinned to c26ed9e5db3d56e41be6b9f56a0b31404e611ea9. This is a separate authoring reference using a subset of the same authored material, not a ChatScript replacement or faithful conversion. 219 direct trigger entries and 483 contextual previous-response entries. No LLM runtime or new cognitive mechanism. Exact and alternative triggers are authored deliberately; full ChatScript semantic concepts are not implemented. Review actual conversation logs before claiming improvement. The long reply bank remains the content source; the portable script is a testable independent control.

## Talk to him

From the repository root, using Python 3:

```sh
python -m pip install rivescript==1.15.0
python authored/portable/chat.py --transcript conversation.jsonl
```

Or supply `--engine /path/to/pinned/rivescript-python` with the interpreter's six dependency available. The console is an isolated authored fictional character, not the learned checkpoint or a migration. Each invocation starts a new conversational session. The transcript is optional and appended locally. No network calls or LLM are needed after dependencies are installed.

The revised public diagnostic suite completed 113 actual exchanges: https://github.com/Azimn/pretorius-2015/actions/runs/47475144020 . See ../../evaluation/CONVERSATION_QUALITY_AUDIT.md for actual remaining defects and scope. Do not treat this tailored test suite as independent proof of fidelity.
