#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
prior="$here/full-native-rejoinder-custody.patch"; test -f "$prior" || prior="$here/../2026-12-30-native-rejoinder-custody/full-native-rejoinder-custody.patch"
git -C "$native" apply "$prior"
rt="$native/research/minimus/runtime"
cd "$rt"; mkdir donor
donor="$here/donor"; test -d "$donor" || donor="$here/../2026-12-29-native-opinions"
cp "$donor"/opinions.c "$donor"/opinions.h "$donor"/bank.inc donor/
old=$(mktemp); cp certified_reply.h "$old"; trap 'rm -f "$old"' EXIT
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION"
make PCRE2_MODE=system BUILD_DIR=build-rejoinder CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
git -C "$native" apply "$here/direct-custody.patch"
make PCRE2_MODE=system BUILD_DIR=build-direct-initial CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
mkdir "$out"
INIT_ARM=direct-initial FIXTURE="$here/fixture.json" ARMS=rejoinder,direct-initial python3 "$here/whole_host_rejoinder.py" --root "$native" --tower "$tower" --out "$out/matched" > "$out/matched.jsonl"
for case in decl-1 why-regression-1 heldout-applause; do
 python3 "$here/test_cold_direct.py" --db "$(find "$out/matched" -path "*rejoinder-*$case-*/dialogue.sqlite3" | head -1)" --old "$old" --new "$rt/certified_reply.h" --headers "$headers" --donor "$rt/donor" --out "$out/isolated-$case" > "$out/tamper-$case.jsonl"
done
INIT_ARM=direct-initial FIXTURE="$here/heldout.json" ARMS=rejoinder,direct-initial python3 "$here/whole_host_rejoinder.py" --root "$native" --tower "$tower" --out "$out/heldout" > "$out/heldout.jsonl"
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
