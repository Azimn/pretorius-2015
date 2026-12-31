#!/bin/sh
# Requires clean pinned native checkout, parent evidence tree, headers and verified seed.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); seed=$(realpath "$3"); out=$(realpath -m "$4")
parent=$(dirname "$here")/2026-12-31-native-repeated-observation
mkdir "$out"
sh "$parent/reproduce-repeat.sh" "$native" "$headers" "$seed" "$out/parent"
git -C "$native" apply "$here/prior-observation.patch"
rt="$native/research/minimus/runtime"
flags=$(sed -n 's/^flags="\(.*\)"$/\1/p' "$(dirname "$parent")/2026-12-31-native-pending-expression-guard/reproduce.sh" | sed "s|\$headers|$headers|g")
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-priorobs CPPFLAGS="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD -DMINIMUS_PRETORIUS_REPEAT_OBSERVATION_CONTEXT -DMINIMUS_PRETORIUS_PRIOR_OBSERVATION_CONTEXT" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all; python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h) >"$out/build.log" 2>&1
cd "$out"
for mode in ordinary before after after-changed both other-social; do
 for side in baseline candidate; do
  arm=repeat2; test "$side" != candidate || arm=priorobs
  MODE=$mode FIXTURE="$here/fixture.json" INIT_ARM=$arm ARMS=$arm python3 "$here/chain_probe.py" --root "$native" --tower "$seed" --out "$side-$mode" >"$side-$mode.jsonl"
 done
done
python3 "$here/score.py"
