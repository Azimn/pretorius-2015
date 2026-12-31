#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); seed=$(realpath "$3"); out=$(realpath -m "$4")
parent=$(dirname "$here")
mkdir "$out"
# Prepare the parent candidate from the original native revision using its exact build recipe.
prep="$parent/2026-12-31-native-account-elaboration/reproduce.sh"
# Run parent build only, keeping its evidence unchanged.
# Place temporary wrapper in the parent evidence directory so relative paths remain valid.
tmp=$(mktemp "$(dirname "$prep")/.build-only.XXXXXX")
trap 'rm -f "$tmp"' EXIT
sed '/cd "\$out"/,$d' "$prep" > "$tmp"
sh "$tmp" "$native" "$headers" "$seed" "$out/parent-build"
git -C "$native" apply "$here/rejoinder-custody.patch"
rt="$native/research/minimus/runtime"
flags=$(sed -n 's/^flags="\(.*\)"$/\1/p' "$parent/2026-12-31-native-pending-expression-guard/reproduce.sh" | sed "s|\$headers|$headers|g")
flags="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD -DMINIMUS_PRETORIUS_REPEAT_OBSERVATION_CONTEXT -DMINIMUS_PRETORIUS_PRIOR_OBSERVATION_CONTEXT -DMINIMUS_PRETORIUS_ACCOUNT_TRANSITION"
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-rejoinder CPPFLAGS="$flags -DMINIMUS_PRETORIUS_ACCOUNT_ELABORATION -DMINIMUS_PRETORIUS_ACCOUNT_REJOINDER_CUSTODY" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all; python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h)
cd "$out"
MODE=ordinary FIXTURE="$here/fixture.json" INIT_ARM=accountmore ARMS=accountmore python3 "$here/probe.py" --root "$native" --tower "$seed" --out baseline > baseline.jsonl &
p1=$!
MODE=ordinary FIXTURE="$here/fixture.json" INIT_ARM=rejoinder ARMS=rejoinder python3 "$here/probe.py" --root "$native" --tower "$seed" --out candidate > candidate.jsonl &
p2=$!
wait "$p1"; wait "$p2"
python3 "$here/score.py" >score.json
