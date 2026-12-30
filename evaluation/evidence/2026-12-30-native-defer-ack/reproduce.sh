#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
prior="$here/../2026-12-30-native-initial-opinion-custody/full-native-direct-custody.patch"
git -C "$native" apply "$prior"
rt="$native/research/minimus/runtime"; cd "$rt"; mkdir donor
cp "$here/../2026-12-29-native-opinions/"opinions.c "$here/../2026-12-29-native-opinions/"opinions.h "$here/../2026-12-29-native-opinions/"bank.inc donor/
old=$(mktemp); cp certified_reply.h "$old"; trap 'rm -f "$old"' EXIT
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION"
make PCRE2_MODE=system BUILD_DIR=build-direct-initial CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
git -C "$native" apply "$here/defer-ack.patch"
make PCRE2_MODE=system BUILD_DIR=build-deferral CPPFLAGS="$flags -DMINIMUS_PRETORIUS_DEFER_ACK" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
make PCRE2_MODE=system BUILD_DIR=build-deferral-off CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
mkdir "$out"
INIT_ARM=direct-initial FIXTURE="$here/fixture.json" ARMS=direct-initial,deferral python3 "$here/whole_host_rejoinder.py" --root "$native" --tower "$tower" --out "$out/matched" > "$out/matched.jsonl"
python3 "$here/test_cold_defer.py" --db "$(find "$out/matched" -path '*deferral-heldout-diagram*/dialogue.sqlite3' | head -1)" --old "$old" --new "$rt/certified_reply.h" --headers "$headers" --donor "$rt/donor" --out "$out/cold" > "$out/cold.jsonl"
INIT_ARM=direct-initial FIXTURE="$here/quick.json" ARMS=deferral-off python3 "$here/whole_host_rejoinder.py" --root "$native" --tower "$tower" --out "$out/flag-off" > "$out/flag-off.jsonl"
python3 "$here/summarize.py" "$out" > "$out/transcript-summary.json"
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
