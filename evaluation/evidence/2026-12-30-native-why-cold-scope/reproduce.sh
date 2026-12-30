#!/bin/sh
# Run from the extracted evidence directory. Both clones are disposable.
# Usage: ./reproduce.sh /absolute/native /absolute/tower /absolute/sqlite-header-dir /absolute/new-output
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); tower=$(realpath "$2"); headers=$(realpath "$3"); out=$4
case "$(git -C "$native" rev-parse HEAD)" in
  027d9f49582f3512c3b77f73ce8d25523a077a3d|1fb99189b97888ea5367196fa9f1c44e6ec3ee5d) ;;
  *) echo 'wrong native revision' >&2; exit 2;;
esac
test "$(git -C "$tower" rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
test -z "$(git -C "$native" status --porcelain)"
test "$(sha256sum "$headers/sqlite3.h" | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
cd "$native"; git apply --check "$here/full-native-why-scope.patch"; git apply "$here/full-native-why-scope.patch"
rt="$native/research/minimus/runtime"; cd "$rt"; cmp certified_reply.h "$here/certified_reply.h"; cmp certified_situated.h "$here/certified_situated.h"
mkdir donor; cp "$here"/donor/* donor/
flags="-I$headers -Idonor -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY"
make PCRE2_MODE=system BUILD_DIR=build-scope CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
cp "$here/old-why-reply.h" certified_reply.h; cp "$here/pre-scope-situated.h" certified_situated.h
make PCRE2_MODE=system BUILD_DIR=build-why CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
cp "$here/completion2-reply.h" certified_reply.h
make PCRE2_MODE=system BUILD_DIR=build-completion2 CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all
cp "$here/certified_reply.h" certified_reply.h; cp "$here/certified_situated.h" certified_situated.h
mkdir "$out"
FIXTURE="$here/scope-fixture.json" ARMS=scope,why python3 "$here/whole_host_scope_extended.py" --root "$native" --tower "$tower" --out "$out/results" > "$out/trials.jsonl"
python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h
