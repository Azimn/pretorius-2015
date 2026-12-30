#!/bin/sh
# Run against disposable clean worktrees. No production databases.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
cd "$native"; git apply --check "$here/full-native-declaration.patch"; git apply "$here/full-native-declaration.patch"
rt="$native/research/minimus/runtime"; cd "$rt"
mkdir donor; cp "$here"/donor/* donor/
for f in event reply situated; do cmp "certified_$f.h" "$here/certified_$f.h"; done
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE"
make PCRE2_MODE=system BUILD_DIR=build-declaration CPPFLAGS="$flags -DMINIMUS_PRETORIUS_DECLARATION" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
for f in event reply situated; do cp "$here/old-$f.h" "certified_$f.h"; done
make PCRE2_MODE=system BUILD_DIR=build-challenge CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
for f in event reply situated; do cp "$here/certified_$f.h" "certified_$f.h"; done
mkdir "$out"
FIXTURE="$here/fixture.json" ARMS=challenge,declaration python3 "$here/whole_host_declaration.py" --root "$native" --tower "$tower" --out "$out/results" > "$out/trials.jsonl"
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
