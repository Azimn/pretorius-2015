#!/bin/sh
# Provide a clean pinned native checkout, verified headers, original enrolled
# synthetic seed, and the containing Pretorius evidence tree.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); seed=$(realpath "$3")
out=$(realpath -m "$4"); evidence=$(dirname "$here")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
test "$(sha256sum "$headers/sqlite3ext.h" | cut -d' ' -f1)" = b184dd1586d935133d37ad76fa353faf0a1021ff2fdedeedcc3498fff74bbb94
test "$(sha256sum "$seed" | cut -d' ' -f1)" = 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2
for patch in 2026-12-30-native-departure/full-native-departure.patch 2026-12-30-native-account-departure/account-departure.patch 2026-12-30-native-contrasted-intention/stay-destination.patch 2026-12-30-native-purpose-pending-act/purpose.patch 2026-12-30-native-account-uncertainty/account-uncertainty.patch 2026-12-30-native-uncertainty-end-to-end/normalize-native.patch; do
 git -C "$native" apply "$evidence/$patch"
done
mkdir "$out"
cd "$native/research/minimus/runtime"
mkdir donor
cp "$evidence/2026-12-29-native-opinions/"opinions.h "$evidence/2026-12-29-native-opinions/"bank.inc donor/
cp "$evidence/2026-12-30-native-reason-supplement/opinions.c" donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION -DMINIMUS_PRETORIUS_DEFER_ACK -DMINIMUS_PRETORIUS_DEFER_WHY -DMINIMUS_PRETORIUS_DEFER_CHALLENGE -DMINIMUS_PRETORIUS_REASON_SUPPLEMENT -DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE -DMINIMUS_PRETORIUS_REPORTED_ACK -DMINIMUS_PRETORIUS_REPORTED_CHAIN -DMINIMUS_PRETORIUS_REPORTED_VARIATION -DMINIMUS_PRETORIUS_PERSONAL_ACCOUNT -DMINIMUS_PRETORIUS_DEPARTURE -DMINIMUS_PRETORIUS_ACCOUNT_DEPARTURE -DMINIMUS_PRETORIUS_STAY_DESTINATION -DMINIMUS_PRETORIUS_PURPOSE_CONTINUATION -DMINIMUS_PRETORIUS_ACCOUNT_UNCERTAINTY"
make -j2 PCRE2_MODE=system BUILD_DIR=build-candidate CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-candidate.log" 2>&1
git -C "$native" apply "$here/pending-guard.patch"
make -j2 PCRE2_MODE=system BUILD_DIR=build-guard CPPFLAGS="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-guard.log" 2>&1
python3 test_reply_binding.py >"$out/regressions.txt"
python3 test_reply_candidate.py certified_situated.h >>"$out/regressions.txt"
cd "$out"
parent="$evidence/2026-12-30-native-purpose-continuation"
FIXTURE="$evidence/2026-12-30-native-account-uncertainty/invitation.json" INIT_ARM=candidate ARMS=candidate python3 "$evidence/2026-12-30-native-uncertainty-end-to-end/interrupt_prefix.py" --root "$native" --tower "$seed" --out interrupted >prefix.jsonl
python3 "$here/recovery_probe.py" --root "$native" --tower "$(find interrupted -name dialogue.sqlite3 -print -quit)" --out matched >matched.jsonl
FIXTURE="$here/social-fixture.json" TURN=5 INIT_ARM=guard ARMS=guard python3 "$here/resume_accepted_social.py" --root "$native" --tower matched/guard-social/state.sqlite3 --out social-resume >social-resume.jsonl
FIXTURE="$here/control-fixture.json" TURN=5 INIT_ARM=guard ARMS=guard python3 "$parent/continuation_replay.py" --root "$native" --tower matched/guard-sense/state.sqlite3 --out continued >continued.jsonl
FIXTURE="$evidence/2026-12-30-native-account-uncertainty/invitation.json" INIT_ARM=candidate ARMS=candidate,guard python3 "$parent/prefix_replay.py" --root "$native" --tower "$seed" --out healthy >healthy.jsonl
python3 "$here/score.py"
