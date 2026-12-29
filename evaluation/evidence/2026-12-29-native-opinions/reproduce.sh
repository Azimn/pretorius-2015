#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=../2026-12-29-native-renderer
test "$(git hash-object "$base/baseline-certified-reply.h")" = 7288c9ce4c64378899e5b1ed40018d6f7c6eaf5c
(cd ../../..; sha256sum -c evaluation/evidence/2026-12-29-native-opinions/BANK_SOURCE.sha256)
d=$(mktemp -d)
trap 'rm -rf "$d"; rm -f native_cases.json' EXIT
sha256sum bank.inc candidate-certified-reply.h > "$d/generated.sha256"
python3 build_bank.py
python3 make_candidate.py
sha256sum -c "$d/generated.sha256"
xz -dc native_cases.json.xz > native_cases.json
sha256sum -c FIXTURE.sha256
cc=${CC:-gcc}
flags="-std=c99 -Wall -Wextra -Werror -pedantic -Os"
"$cc" $flags -fPIC -shared opinions.c -o "$d/native.so"
"$cc" $flags -fPIC -shared -fsanitize=undefined -fno-sanitize-recover=all opinions.c -o "$d/ubsan.so"
python3 run.py "$d/native.so" > "$d/native.jsonl"
python3 run.py "$d/ubsan.so" > "$d/ubsan.jsonl"
xz -dc native.jsonl.xz > "$d/expected.jsonl"
cmp "$d/native.jsonl" "$d/expected.jsonl"
cmp "$d/native.jsonl" "$d/ubsan.jsonl"
"$cc" $flags -DBASELINE "$base/native_harness.c" -l:libsqlite3.so.0 -lcrypto -o "$d/base"
"$cc" $flags "$base/native_harness.c" -l:libsqlite3.so.0 -lcrypto -o "$d/old"
"$cc" $flags host_harness.c opinions.c -l:libsqlite3.so.0 -lcrypto -o "$d/candidate"
python3 host_run.py "$d/base" "$d/old" "$d/candidate" > "$d/host.jsonl"
xz -dc host.jsonl.xz > "$d/expected-host.jsonl"
cmp "$d/host.jsonl" "$d/expected-host.jsonl"
cp "$base/run.py" "$base/cases.json" "$d/"
python3 "$d/run.py" > "$d/prior-native.jsonl"
cmp "$d/prior-native.jsonl" prior-native.jsonl
cp "$base/test_reply_binding.py" "$d/"
cp candidate-certified-reply.h "$d/certified_reply.h"
python3 "$d/test_reply_binding.py" > "$d/min-binding.jsonl"
cmp "$d/min-binding.jsonl" min-binding.jsonl
mkdir -p "$d/abi"
cp i386-string-abi.h "$d/abi/string.h"
"$cc" -m32 -march=pentium3 $flags -ffreestanding -fno-pie -fstack-usage -I"$d/abi" -c opinions.c -o "$d/pentium3.o"
size "$d/pentium3.o"
echo "Native bank, 1063 host control/experiment rows, 70 former native rows and 20 binding rows exact."
