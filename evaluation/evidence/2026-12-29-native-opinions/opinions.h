#ifndef P99_OPINIONS_H
#define P99_OPINIONS_H
#include <stddef.h>
/* Opt-in renderer. The host owns verified actor identity, intention, prior
 * delivery, topic custody, boundaries, and immutable policy/version. Do not
 * treat this optional lookup as a general-purpose visitor input interpreter.
 * Returned pointers are immutable, zero allocation, valid for process life. */
#define P99_VERSION "pretorius-opinions500-c99-v1"
struct p99_result {const char *id; const char *speech;};
enum p99_act {P99_OPINION=0,P99_WHY=1,P99_CHALLENGE=2,P99_RELATED=3};
/* Exact internal card ID only. Explicit length; NUL/invalid IDs fail closed.
 * WHY, CHALLENGE, RELATED require host-verified delivered card, open topic,
 * no stronger intention; this function does not attest those prerequisites. */
struct p99_result p99_render(const char *id,size_t n,enum p99_act act);
/* Conservative direct question candidate only; caller must establish speech
 * is one owned, direct visitor span and resolve higher-priority intentions.
 * No semantic alias, subject inference, conjunction splitting, factual answer,
 * state change, delivery or rehearing is performed. */
struct p99_result p99_direct(const char *text,size_t n);
#endif
