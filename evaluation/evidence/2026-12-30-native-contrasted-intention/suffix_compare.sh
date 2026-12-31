#!/bin/sh
# From freshly built baseline and revised hosts (see reproduce.sh).
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); initial=$(realpath "$2"); out=$(realpath -m "$3")
mkdir "$out"
FIXTURE="$here/prefix.json" INIT_ARM=baseline ARMS=baseline python3 "$here/replay.py" --root "$native" --tower "$initial" --out "$out/prefix" >"$out/prefix.jsonl"
db=$(find "$out/prefix" -name dialogue.sqlite3 -print -quit)
test -n "$db"
sha256sum "$db"
for f in "$here"/fixtures/*.json; do
 name=$(basename "$f" .json)
 for arm in baseline revised; do
  FIXTURE="$f" INIT_ARM=baseline ARMS="$arm" python3 "$here/suffix_replay.py" --root "$native" --tower "$db" --out "$out/$arm-$name" >"$out/$arm-$name.jsonl"
 done
done
