#!/bin/sh
# Run against clean pinned native checkout and exact donor checkout.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); initial=$(realpath "$3"); out=$(realpath -m "$4")
prior="$here/../2026-12-30-native-contrasted-intention"
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h"|cut -d' ' -f1)" = abd1514e0351f79393d1be882830afdb40a8099e8257f311f0bfdf8486f11bea
test "$(sha256sum "$headers/sqlite3ext.h"|cut -d' ' -f1)" = 9a91de0d5e5ccc04ec59041275c67972d6f8894f7543a10033e387b69987beb5
test "$(sha256sum "$initial"|cut -d' ' -f1)" = 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2
git -C "$native" apply "$prior/../2026-12-30-native-departure/full-native-departure.patch"
git -C "$native" apply "$prior/../2026-12-30-native-account-departure/account-departure.patch"
git -C "$native" apply "$prior/stay-destination.patch"
cd "$native/research/minimus/runtime"
mkdir donor
cp "$prior/../2026-12-29-native-opinions/"opinions.h "$prior/../2026-12-29-native-opinions/"bank.inc donor/
cp "$prior/../2026-12-30-native-reason-supplement/opinions.c" donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION -DMINIMUS_PRETORIUS_DEFER_ACK -DMINIMUS_PRETORIUS_DEFER_WHY -DMINIMUS_PRETORIUS_DEFER_CHALLENGE -DMINIMUS_PRETORIUS_REASON_SUPPLEMENT -DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE -DMINIMUS_PRETORIUS_REPORTED_ACK -DMINIMUS_PRETORIUS_REPORTED_CHAIN -DMINIMUS_PRETORIUS_REPORTED_VARIATION -DMINIMUS_PRETORIUS_PERSONAL_ACCOUNT -DMINIMUS_PRETORIUS_DEPARTURE -DMINIMUS_PRETORIUS_ACCOUNT_DEPARTURE -DMINIMUS_PRETORIUS_STAY_DESTINATION"
mkdir "$out"
make -j2 PCRE2_MODE=system BUILD_DIR=build-baseline CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all >"$out/build.log" 2>&1
python3 test_reply_binding.py > "$out/regressions.txt"
python3 test_reply_candidate.py certified_situated.h >> "$out/regressions.txt"
FIXTURE="$here/prefix.json" INIT_ARM=baseline ARMS=baseline python3 "$here/prefix_replay.py" --root "$native" --tower "$initial" --out "$out/prefix" >"$out/prefix.jsonl"
db=$(find "$out/prefix" -name dialogue.sqlite3 -print -quit)
for ctx in destination stay; do
 FIXTURE="$here/$ctx.json" INIT_ARM=baseline ARMS=baseline python3 "$here/continuation_replay.py" --root "$native" --tower "$db" --out "$out/$ctx" >"$out/$ctx.jsonl"
 d=$(find "$out/$ctx" -name dialogue.sqlite3 -print -quit)
 FIXTURE="$here/probes.json" TURN=7 INIT_ARM=baseline ARMS=baseline python3 "$here/continuation_replay.py" --root "$native" --tower "$d" --out "$out/$ctx-probes" >"$out/$ctx-probes.jsonl"
done
