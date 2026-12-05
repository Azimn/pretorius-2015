# Direct authored Pretorius reference

A separate conversational control, not an extension of the developmental learner. Original writing only. The target is the released film performance, with reconstructed historical events used as fictional biography. See ../PROJECT_NOTES.md and ../performance/REFERENCE.md. The control is intended for mature, pre-film conversations, not for insertion into earlier checkpoints.

The authoring packet JSON preserves narrative sequence, responders, and anticipated rejoinders. The .top files implement them directly in ChatScript. No new cognitive subsystem, runtime learning, or LLM required. Initial inventory: 13 subject packets, 41 packet gambits, 110 responder entries including global responders, 85 contextual rejoinders (plus introduction topic). Counts describe authored content, not conversational quality. Some responders delegate to the topic rather than supplying distinct lines.

Run using the pinned upstream ChatScript executable: copy the contents of this RAWDATA directory into the upstream RAWDATA directory, create LOGS USERS TMP TOPIC VERIFY if absent, run the executable from upstream root with local build1=filesPretoriusRef.txt, then start the local server. This build is isolated from the historical native scripts. Compilation and conversational results must be independently verified. Never call these authored memories lived experience.

An initial quality smoke test will run novel paraphrases against this control; the public test prompts are development probes, not a blind evaluation. Preserve raw transcripts and report failures.
