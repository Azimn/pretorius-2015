#!/bin/sh
# Disposable pinned worktrees, never a production database.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
git -C "$native" apply "$here/full-native-fallback-custody.patch"
rt="$native/research/minimus/runtime"
cd "$rt"; mkdir donor; cp "$here"/donor/* donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION"
make PCRE2_MODE=system BUILD_DIR=build-custody CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
git -C "$native" apply "$here/rejoinder-custody.patch"
make PCRE2_MODE=system BUILD_DIR=build-rejoinder CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
mkdir "$out"
for arm in custody rejoinder; do
 INIT_ARM="$arm" FIXTURE="$here/fixture.json" ARMS="$arm" python3 "$here/whole_host_rejoinder.py" --root "$native" --tower "$tower" --out "$out/$arm" > "$out/$arm.jsonl"
done
for case in decl-1 why-regression-1 decl-control-8; do
 python3 "$here/test_cold_rejoinder.py" --db "$(find "$out/custody" -path "*$case-*/dialogue.sqlite3" | head -1)" --old "$here/old-reply.h" --new "$rt/certified_reply.h" --headers "$headers" --donor "$here/donor" --out "$out/isolated-$case" > "$out/tamper-$case.jsonl"
done
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
