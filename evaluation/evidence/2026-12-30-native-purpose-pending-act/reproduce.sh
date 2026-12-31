#!/bin/sh
# Execute after obtaining official sqlite amalgamation 3.46.1 headers and the
# exact synthetic initial DB from the archived reason-supplement evidence.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); initial=$(realpath "$3"); out=$(realpath -m "$4")
prior="$here/../2026-12-30-native-contrasted-intention"
parent="$here/../2026-12-30-native-purpose-continuation"
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
test "$(sha256sum "$headers/sqlite3ext.h" | cut -d' ' -f1)" = b184dd1586d935133d37ad76fa353faf0a1021ff2fdedeedcc3498fff74bbb94
test "$(sha256sum "$initial" | cut -d' ' -f1)" = 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2
git -C "$native" apply "$prior/../2026-12-30-native-departure/full-native-departure.patch"
git -C "$native" apply "$prior/../2026-12-30-native-account-departure/account-departure.patch"
git -C "$native" apply "$prior/stay-destination.patch"
git -C "$native" apply "$here/purpose.patch"
cd "$native/research/minimus/runtime"
mkdir donor "$out"
cp "$prior/../2026-12-29-native-opinions/"opinions.h "$prior/../2026-12-29-native-opinions/"bank.inc donor/
cp "$prior/../2026-12-30-native-reason-supplement/opinions.c" donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION -DMINIMUS_PRETORIUS_DEFER_ACK -DMINIMUS_PRETORIUS_DEFER_WHY -DMINIMUS_PRETORIUS_DEFER_CHALLENGE -DMINIMUS_PRETORIUS_REASON_SUPPLEMENT -DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE -DMINIMUS_PRETORIUS_REPORTED_ACK -DMINIMUS_PRETORIUS_REPORTED_CHAIN -DMINIMUS_PRETORIUS_REPORTED_VARIATION -DMINIMUS_PRETORIUS_PERSONAL_ACCOUNT -DMINIMUS_PRETORIUS_DEPARTURE -DMINIMUS_PRETORIUS_ACCOUNT_DEPARTURE -DMINIMUS_PRETORIUS_STAY_DESTINATION"
make -j2 PCRE2_MODE=system BUILD_DIR=build-baseline CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-base.log" 2>&1
make -j2 PCRE2_MODE=system BUILD_DIR=build-candidate CPPFLAGS="$flags -DMINIMUS_PRETORIUS_PURPOSE_CONTINUATION" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-candidate.log" 2>&1
python3 test_reply_binding.py >"$out/regressions.txt"
python3 test_reply_candidate.py certified_situated.h >>"$out/regressions.txt"
FIXTURE="$parent/prefix.json" INIT_ARM=baseline ARMS=baseline python3 "$parent/prefix_replay.py" --root "$native" --tower "$initial" --out "$out/prefix" >"$out/prefix.jsonl"
db=$(find "$out/prefix" -name dialogue.sqlite3 -print -quit)
for ctx in destination stay; do
 FIXTURE="$parent/$ctx.json" INIT_ARM=baseline ARMS=baseline python3 "$parent/continuation_replay.py" --root "$native" --tower "$db" --out "$out/$ctx" >"$out/$ctx.jsonl"
 d=$(find "$out/$ctx" -name dialogue.sqlite3 -print -quit)
 FIXTURE="$here/probes.json" TURN=7 INIT_ARM=baseline ARMS=baseline,candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$d" --out "$out/$ctx-probes" >"$out/$ctx-probes.jsonl"
done
FIXTURE="$here/preceding-controls.json" INIT_ARM=baseline ARMS=baseline,candidate python3 "$prior/suffix_replay.py" --root "$native" --tower "$db" --out "$out/preceding-controls" >"$out/preceding-controls.jsonl"
d=$(find "$out/destination-probes" -path '*candidate-direct-Henry-*/dialogue.sqlite3' -print -quit)
FIXTURE="$here/after-answer.json" TURN=8 INIT_ARM=candidate ARMS=candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$d" --out "$out/after-answer" >"$out/after-answer.jsonl"
python3 "$here/summarize.py" "$out" >"$out/summary.json"
