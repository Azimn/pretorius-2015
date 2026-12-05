# Adaptive late visit: development cycle 01

Baseline: `59ba8f6678a8012841215d33931d755efacf8493`, scene-batch candidate. Native engine: ChatScript 13.4, upstream `8ff9006b5ddee13a067a39285ba50744f6ba7089`, bundled Linux executable. Both builds ran through the repository's real loopback interview runner. Compiler warnings remain. Python regression: 42 tests passed. The background build had to run without optional `strace` on this host because the sandbox disallows ptrace; the compiler and server themselves ran.

## Observe and diagnose

[Baseline interactive interview](baseline-interactive.jsonl): 12 turns, with each question chosen after reading the previous runtime response. Opening greeting: “Good evening. Do come in.” The blunt fallback appeared eight times. Not all failures were fallbacks, and not all fallbacks imply poor performance. A statement of intent after “Never mind” was missed. A follow-up about today's experiment got an occupation answer.

A first authoring-only trial changed only one replayed turn. That pointed away from simply adding more trigger phrases: many of the missed requests came after an unmatched opening clause. In ChatScript's main controller, immediate fallback consumes the first unmatched sentence's opportunity to respond. Use documented [sentence-aware control](https://github.com/ChatScript/ChatScript/blob/8ff9006b5ddee13a067a39285ba50744f6ba7089/WIKI/ESOTERIC-CHATSCRIPT/ChatScript-Control-Scripts.md) to defer fallback while input remains. Matched responders still have priority; the patch does not pretend to answer every clause.

## Author and execute

Added original late-visit, hospitality, fatigue and damaged-vessel exchanges, using bounded ordered patterns and nested rejoinders. The adult laboratory incident is fictional authored material, not film dialogue or learned autobiography. The writing method follows Bruce Wilcox's account of Sue Wilcox's topic skeletons and response-dependent rejoinders in [Winning the Loebner's](https://chatscript.sourceforge.net/Documentation/Paper-%20WinningTheLoebners.pdf). No new parser or cognitive module. The stage does not claim audiovisual review.

[Matched transcripts](matched-replies.jsonl) use separate fresh native user stores. On the previous 291 turns, nine replies changed; the exact line “I am afraid I do not follow you.” fell from 35 to 29. On the 12-turn development replay it fell from eight to zero. Those are exact-line counts, not the counts of all generic replies or evidence of naturalness. “Did something break?” still got a misplaced disagreement reply. “I'll say good night” was not answered when a preceding apology matched.

[New adaptive candidate interview](candidate-interactive.jsonl): 13 turns, with each visitor turn chosen from the previous reply. The opening was “I have been considering the difference between an ingenious apparatus and a living thing.” The interactive runner reused the user ID after a greeting-only check; no earlier substantive visitor exchange was present for that ID. No raw dialogue line was removed. The Doctor answered the offer of company, then stayed with the vessel through where it split and whether it could be mended. He lost the thread on who might make another, mistook a visitor's report about a friend for a question about his own friends, and missed a titled farewell. This was a short developer-led test, not a blind or human evaluation.

Reproduce the fixed compare using each revision and a separate disposable checkout of the pinned engine for each:

```sh
python evaluation/authored_interview.py --chatscript /path/to/fresh-13.4 --output matched --scene-batch --probe-file /path/to/matched-cases.json
```

## Next action

Separate first-person offers to help from directed questions about Pretorius. Test a polite exit followed by a new request and its reverse order; keep the real exit behavior when it is the social point. Test the resulting candidate in another adaptive exchange without feeding it this transcript, and preserve a distinct control. Do not restart the accelerated historical curriculum on this evidence.
