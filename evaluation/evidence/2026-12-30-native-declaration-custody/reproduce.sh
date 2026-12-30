#!/bin/sh
# Disposable pinned worktrees, not production.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$(realpath -m "$4")
test "$(git -C "$native" rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
git -C "$native" apply "$here/full-native-declaration.patch"
rt="$native/research/minimus/runtime"
cd "$rt"; mkdir donor; cp "$here"/donor/* donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -DMINIMUS_PRETORIUS_CHALLENGE -DMINIMUS_PRETORIUS_DECLARATION"
make PCRE2_MODE=system BUILD_DIR=build-declaration CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
git -C "$native" apply "$here/fallback-custody.patch"
make PCRE2_MODE=system BUILD_DIR=build-custody CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
mkdir "$out"
for arm in declaration custody; do
 INIT_ARM="$arm" FIXTURE="$here/fixture.json" ARMS="$arm" python3 "$here/whole_host_fallback.py" --root "$native" --tower "$tower" --out "$out/$arm" > "$out/$arm.jsonl"
done
python3 "$here/test_cold_declaration.py" --db "$(find "$out/declaration" -path '*decl-control-1*/dialogue.sqlite3' | head -1)" --old "$here/old-reply.h" --new "$rt/certified_reply.h" --headers "$headers" --donor "$here/donor" --out "$out/isolated" > "$out/tamper.jsonl"
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
