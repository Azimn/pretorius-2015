#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); initial=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h"|cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
test "$(sha256sum "$headers/sqlite3ext.h"|cut -d' ' -f1)" = b184dd1586d935133d37ad76fa353faf0a1021ff2fdedeedcc3498fff74bbb94
test "$(sha256sum "$initial"|cut -d' ' -f1)" = 35cb3f2492220fec683a0e733ee74d6ce0785665e935c0615a21e236adc9c7d2
git -C "$native" apply "$here/../2026-12-30-native-departure/full-native-departure.patch"
cd "$native/research/minimus/runtime"
mkdir donor
cp "$here/../2026-12-29-native-opinions/"opinions.h "$here/../2026-12-29-native-opinions/"bank.inc donor/
cp "$here/../2026-12-30-native-reason-supplement/opinions.c" donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION -DMINIMUS_PRETORIUS_DEFER_ACK -DMINIMUS_PRETORIUS_DEFER_WHY -DMINIMUS_PRETORIUS_DEFER_CHALLENGE -DMINIMUS_PRETORIUS_REASON_SUPPLEMENT -DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE -DMINIMUS_PRETORIUS_REPORTED_ACK -DMINIMUS_PRETORIUS_REPORTED_CHAIN -DMINIMUS_PRETORIUS_REPORTED_VARIATION -DMINIMUS_PRETORIUS_PERSONAL_ACCOUNT -DMINIMUS_PRETORIUS_DEPARTURE"
mkdir "$out"
make PCRE2_MODE=system BUILD_DIR=build-baseline CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
git -C "$native" apply "$here/account-departure.patch"
make PCRE2_MODE=system BUILD_DIR=build-candidate CPPFLAGS="$flags -DMINIMUS_PRETORIUS_ACCOUNT_DEPARTURE" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
FIXTURE="$here/sixth-fixture.json" INIT_ARM=baseline ARMS=baseline,candidate python3 "$here/sixth_replay.py" --root "$native" --tower "$initial" --out "$out/matched" > "$out/matched.jsonl"
FIXTURE="$here/../2026-12-30-native-departure/fixture.json" INIT_ARM=baseline ARMS=candidate python3 "$here/../2026-12-30-native-departure/fifth_replay.py" --root "$native" --tower "$initial" --out "$out/regression" > "$out/regression.jsonl"
python3 test_reply_binding.py
python3 test_reply_candidate.py certified_situated.h
