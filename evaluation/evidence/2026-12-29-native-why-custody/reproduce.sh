#!/bin/sh
set -eu
cd "$(dirname "$0")"
test "$(git hash-object parent-situated.h)" = 63da77493d4700ed6404fdba86f7d55428ac2eb2
cmp parent-reply.h ../2026-12-29-native-opinions/candidate-certified-reply.h
sha256sum -c FIXTURE.sha256
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT
sha256sum candidate-reply.h candidate-situated.h candidate-slice.h reply.patch situated.patch > "$d/gen"
python3 make_candidate.py
sha256sum -c "$d/gen"
p=$(pwd); op="$(realpath ../2026-12-29-native-opinions)"
mkdir -p "$d/tree/research/minimus/runtime" "$d/old" "$d/new" "$d/legacy"
cp parent-reply.h "$d/tree/research/minimus/runtime/certified_reply.h"
cp parent-situated.h "$d/tree/research/minimus/runtime/certified_situated.h"
(cd "$d/tree"; git apply --check "$p/reply.patch" "$p/situated.patch"; git apply "$p/reply.patch" "$p/situated.patch")
cmp candidate-reply.h "$d/tree/research/minimus/runtime/certified_reply.h"
cmp candidate-situated.h "$d/tree/research/minimus/runtime/certified_situated.h"
cp parent-reply.h "$d/old/certified_reply.h"
cp ../2026-12-29-native-host-binding/candidate-slice.h "$d/old/candidate-slice.h"
cp candidate-reply.h "$d/new/certified_reply.h"
cp candidate-slice.h "$d/new/candidate-slice.h"
cp ../2026-12-29-native-renderer/baseline-certified-reply.h "$d/legacy/certified_reply.h"
cp ../2026-12-29-native-host-binding/baseline-slice.h "$d/legacy/baseline-slice.h"
for arm in old new legacy; do
 sed "s|../2026-12-29-native-opinions/sqlite_abi.h|$op/sqlite_abi.h|" host.c > "$d/$arm/host.c"
done
cc=${CC:-gcc}
flags="-std=c99 -Wall -Wextra -Werror -pedantic -Os"
test "$(git hash-object dialogue_moves.c)" = 45f821e811f369d1968397358f56d25343998a31
test "$(git hash-object dialogue_moves.h)" = 3ecdc05f8a08f2a772c598ebdf8243fec0fc1a97
"$cc" $flags -shared -fPIC dialogue_moves.c -o "$d/md.so"
export MD_LIB="$d/md.so"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -I"$op" "$d/old/host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/old/host"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -I"$op" "$d/new/host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/new/off"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -I"$op" "$d/new/host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/new/on"
"$cc" $flags -fsanitize=undefined -fno-sanitize-recover=all -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -I"$op" "$d/new/host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/new/ubsan"
python3 run.py "$d/old/host" "$d/new/on" "$d/new/off" > "$d/results"
python3 run.py "$d/old/host" "$d/new/ubsan" "$d/new/off" > "$d/ubsan"
cmp "$d/results" "$d/ubsan"
python3 heldout.py "$d/old/host" "$d/new/on" "$d/new/off" > "$d/heldout"
python3 heldout.py "$d/old/host" "$d/new/ubsan" "$d/new/off" > "$d/heldout-ubsan"
cmp "$d/heldout" "$d/heldout-ubsan"
cmp "$d/results" results.jsonl
cmp "$d/heldout" heldout.jsonl
# Entire earlier fixture runs with new source and original harness CLI.
sed "s|../2026-12-29-native-opinions/sqlite_abi.h|$op/sqlite_abi.h|" ../2026-12-29-native-host-binding/host.c > "$d/new/previous-host.c"
"$cc" $flags -I"$op" "$d/new/previous-host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/new/previous-off"
sed "s|../2026-12-29-native-opinions/sqlite_abi.h|$op/sqlite_abi.h|" ../2026-12-29-native-host-binding/host.c > "$d/legacy/previous-host.c"
"$cc" $flags -DBASELINE "$d/legacy/previous-host.c" -l:libsqlite3.so.0 -lcrypto -o "$d/legacy/previous"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -DMINIMUS_PRETORIUS_WHY -I"$op" "$d/new/previous-host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/new/previous-on"
python3 prior_regression.py "$d/legacy/previous" "$d/new/previous-off" "$d/new/previous-on" > "$d/prior"
cmp "$d/prior" ../2026-12-29-native-host-binding/host.jsonl
echo "Earlier 51 source-bound rows preserved exactly, with missing request column supplied."
size "$d/old/host" "$d/new/off" "$d/new/on"
echo "54 source-bound rows and 44 held-out refusals; UBSan matched."
