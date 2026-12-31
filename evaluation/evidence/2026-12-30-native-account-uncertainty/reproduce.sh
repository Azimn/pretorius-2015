#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); initial=$(realpath "$3"); out=$(realpath -m "$4")
parent="$here/../2026-12-30-native-purpose-continuation"
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
test "$(sha256sum "$headers/sqlite3ext.h" | cut -d' ' -f1)" = b184dd1586d935133d37ad76fa353faf0a1021ff2fdedeedcc3498fff74bbb94
test "$(sha256sum "$initial" | cut -d' ' -f1)" = 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2
git -C "$native" apply "$here/../2026-12-30-native-departure/full-native-departure.patch"
git -C "$native" apply "$here/../2026-12-30-native-account-departure/account-departure.patch"
git -C "$native" apply "$here/../2026-12-30-native-contrasted-intention/stay-destination.patch"
git -C "$native" apply "$here/../2026-12-30-native-purpose-pending-act/purpose.patch"
cd "$native/research/minimus/runtime"
mkdir donor "$out"
cp "$here/../2026-12-29-native-opinions/"opinions.h "$here/../2026-12-29-native-opinions/"bank.inc donor/
cp "$here/../2026-12-30-native-reason-supplement/opinions.c" donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION -DMINIMUS_PRETORIUS_DEFER_ACK -DMINIMUS_PRETORIUS_DEFER_WHY -DMINIMUS_PRETORIUS_DEFER_CHALLENGE -DMINIMUS_PRETORIUS_REASON_SUPPLEMENT -DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE -DMINIMUS_PRETORIUS_REPORTED_ACK -DMINIMUS_PRETORIUS_REPORTED_CHAIN -DMINIMUS_PRETORIUS_REPORTED_VARIATION -DMINIMUS_PRETORIUS_PERSONAL_ACCOUNT -DMINIMUS_PRETORIUS_DEPARTURE -DMINIMUS_PRETORIUS_ACCOUNT_DEPARTURE -DMINIMUS_PRETORIUS_STAY_DESTINATION -DMINIMUS_PRETORIUS_PURPOSE_CONTINUATION"
make -j2 PCRE2_MODE=system BUILD_DIR=build-baseline CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-base.log" 2>&1
git -C "$native" apply "$here/account-uncertainty.patch"
make -j2 PCRE2_MODE=system BUILD_DIR=build-candidate CPPFLAGS="$flags -DMINIMUS_PRETORIUS_ACCOUNT_UNCERTAINTY" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build-candidate.log" 2>&1
python3 test_reply_binding.py >"$out/regressions.txt"
python3 test_reply_candidate.py certified_situated.h >>"$out/regressions.txt"
for ctx in invitation repeat; do
 FIXTURE="$here/$ctx.json" INIT_ARM=baseline ARMS=baseline python3 "$parent/prefix_replay.py" --root "$native" --tower "$initial" --out "$out/$ctx" >"$out/$ctx.jsonl"
done
d=$(find "$out/invitation" -name dialogue.sqlite3 -print -quit)
e=$(find "$out/repeat" -name dialogue.sqlite3 -print -quit)
FIXTURE="$here/probes.json" TURN=5 INIT_ARM=baseline ARMS=baseline,candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$d" --out "$out/invitation-probes" >"$out/invitation-probes.jsonl"
FIXTURE="$here/repeat-probes.json" TURN=5 INIT_ARM=baseline ARMS=baseline,candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$e" --out "$out/repeat-probes" >"$out/repeat-probes.jsonl"
python3 -c 'import json,sys;json.dump(json.load(open(sys.argv[1]))[:1],open(sys.argv[2],"w"))' "$here/probes.json" "$out/smoke-fixture.json"
FIXTURE="$out/smoke-fixture.json" TURN=5 INIT_ARM=baseline ARMS=candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$d" --out "$out/smoke" >"$out/smoke.jsonl"
d=$(find "$out/smoke" -name dialogue.sqlite3 -print -quit)
FIXTURE="$here/after-uncertainty.json" TURN=6 INIT_ARM=candidate ARMS=candidate python3 "$parent/continuation_replay.py" --root "$native" --tower "$d" --out "$out/after-uncertainty" >"$out/after-uncertainty.jsonl"
python3 "$here/summarize.py" "$out" >"$out/summary.json"
