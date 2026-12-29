#!/bin/sh
set -eu
cd "$(dirname "$0")"
test "$(git hash-object baseline-certified_situated.h)" = b3f221c0d4ee621013e607397d34adaeb2732fdc
test "$(git hash-object ../2026-12-29-native-renderer/baseline-certified-reply.h)" = 7288c9ce4c64378899e5b1ed40018d6f7c6eaf5c
sha256sum -c FIXTURE.sha256
sha256sum -c LIFECYCLE.sha256
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
sha256sum candidate-certified_situated.h trusted-binding.patch baseline-slice.h candidate-slice.h > "$d/generated"
python3 make_candidate.py
sha256sum -c "$d/generated"
mkdir -p "$d/source/research/minimus/runtime" "$d/base" "$d/cand"
cp baseline-certified_situated.h "$d/source/research/minimus/runtime/certified_situated.h"
p=$(pwd)
(cd "$d/source"; git apply --check "$p/trusted-binding.patch"; git apply "$p/trusted-binding.patch")
cmp "$d/source/research/minimus/runtime/certified_situated.h" candidate-certified_situated.h
cp ../2026-12-29-native-renderer/baseline-certified-reply.h "$d/base/certified_reply.h"
cp ../2026-12-29-native-opinions/candidate-certified-reply.h "$d/cand/certified_reply.h"
op=../2026-12-29-native-opinions
cc=${CC:-gcc}
flags="-std=c99 -Wall -Wextra -Werror -pedantic -Os"
"$cc" $flags -DBASELINE -I"$d/base" host.c -l:libsqlite3.so.0 -lcrypto -o "$d/baseline"
"$cc" $flags -I"$d/cand" -I"$op" host.c "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/off"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -I"$d/cand" -I"$op" host.c "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/on"
python3 runner.py "$d/baseline" "$d/off" "$d/on" > "$d/host.jsonl"
python3 lifecycle_run.py "$d/baseline" "$d/off" "$d/on" > "$d/lifecycle.jsonl"
cmp "$d/host.jsonl" host.jsonl
cmp "$d/lifecycle.jsonl" lifecycle.jsonl
"$cc" $flags -fsanitize=undefined -fno-sanitize-recover=all -DMINIMUS_PRETORIUS_OPINIONS500 -I"$d/cand" -I"$op" host.c "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/ubsan"
python3 runner.py "$d/baseline" "$d/off" "$d/ubsan" > "$d/ubsan.jsonl"
cmp "$d/host.jsonl" "$d/ubsan.jsonl"
python3 lifecycle_run.py "$d/baseline" "$d/off" "$d/ubsan" > "$d/ubsan-life.jsonl"
cmp "$d/lifecycle.jsonl" "$d/ubsan-life.jsonl"
# Reproduce observed pregate defect, not merely assert the fix.
mkdir -p "$d/preguard"
python3 - "$d/preguard" <<'PY'
import sys
from pathlib import Path
s=Path("preguard-certified_situated.h").read_text()
a=s.index('#include "certified_reply.h"');b=s.index('/* The trusted Tower host operates',a)
(Path(sys.argv[1])/'candidate-slice.h').write_text(s[a:b])
PY
# Quoted include lookup searches the source directory first, so place harness in separate dir; adjust only ABI include.
sed "s|../2026-12-29-native-opinions/sqlite_abi.h|$p/../2026-12-29-native-opinions/sqlite_abi.h|" host.c > "$d/preguard/host.c"
"$cc" $flags -DMINIMUS_PRETORIUS_OPINIONS500 -I"$d/cand" -I"$op" "$d/preguard/host.c" "$op/opinions.c" -l:libsqlite3.so.0 -lcrypto -o "$d/before"
python3 downgrade_probe.py "$d/baseline" "$d/before" > "$d/downgrade-before.jsonl"
cmp "$d/downgrade-before.jsonl" downgrade-before.jsonl
echo "51 actual situated preparation/intent rows, five version custody scenarios, UBSan and preguard downgrade counterexample reproduced."
