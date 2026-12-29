#!/bin/sh
set -eu
cd "$(dirname "$0")"
test "$(git hash-object baseline-certified-reply.h)" = 7288c9ce4c64378899e5b1ed40018d6f7c6eaf5c
test "$(git hash-object test_reply_binding.py)" = 5fa104593392ad886dad074886642b4fa14b59ba
sha256sum -c FIXTURE.sha256
python3 make_candidate.py
cc=${CC:-gcc}
# REAL_SQLITE_HEADER may be supplied on a system with the normal SQLite SDK.
"$cc" -std=c99 -Wall -Wextra -Werror -pedantic -Os ${SQLITE_HEADER_FLAG:-} -DBASELINE native_harness.c -l:libsqlite3.so.0 -lcrypto -o base
"$cc" -std=c99 -Wall -Wextra -Werror -pedantic -Os ${SQLITE_HEADER_FLAG:-} native_harness.c -l:libsqlite3.so.0 -lcrypto -o candidate
python3 run.py
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp test_reply_binding.py "$d/"
cp baseline-certified-reply.h "$d/certified_reply.h"
python3 "$d/test_reply_binding.py" > "$d/base.jsonl"
cp candidate-certified-reply.h "$d/certified_reply.h"
python3 "$d/test_reply_binding.py" > "$d/candidate.jsonl"
cmp "$d/base.jsonl" "$d/candidate.jsonl"
cat "$d/candidate.jsonl"
