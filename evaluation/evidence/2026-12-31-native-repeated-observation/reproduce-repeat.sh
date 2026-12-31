#!/bin/sh
# Run from an artifact checkout. Native checkout must begin clean at the
# parent pin; seed and SQLite headers are the same verified parent inputs.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); seed=$(realpath "$3"); out=$(realpath -m "$4")
parent=$(dirname "$here")/2026-12-31-native-pending-expression-guard
mkdir "$out"
sh "$parent/reproduce.sh" "$native" "$headers" "$seed" "$out/parent"
git -C "$native" apply "$here/repeat-observation.patch"
rt="$native/research/minimus/runtime"
flags=$(sed -n 's/^flags="\(.*\)"$/\1/p' "$parent/reproduce.sh" | sed "s|\$headers|$headers|g")
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-repeat2 CPPFLAGS="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD -DMINIMUS_PRETORIUS_REPEAT_OBSERVATION_CONTEXT" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all; python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h) >"$out/build-and-regression.log" 2>&1
cd "$out"
python3 "$here/seed_recovery.py" --root "$native" --tower "$(find parent/interrupted -name dialogue.sqlite3 -print -quit)" --out seed-only >seed-only.jsonl
for mode in ordinary before after before-changed after-changed other-social; do
 MODE=$mode FIXTURE="$here/fixture.json" TURN=5 INIT_ARM=guard ARMS=guard,repeat2 python3 "$here/matched_repeat.py" --root "$native" --tower seed-only/guard-social/state.sqlite3 --out "qual-$mode" >"$mode.jsonl"
done
for mode in before after; do
 MODE=$mode FIXTURE="$here/negative.json" TURN=5 INIT_ARM=guard ARMS=guard,repeat2 python3 "$here/matched_repeat.py" --root "$native" --tower seed-only/guard-social/state.sqlite3 --out "qual-neg-$mode" >"neg-$mode.jsonl"
done
FIXTURE="$(dirname "$here")/2026-12-30-native-account-uncertainty/invitation.json" INIT_ARM=guard ARMS=guard,repeat2 python3 "$(dirname "$here")/2026-12-30-native-purpose-continuation/prefix_replay.py" --root "$native" --tower "$seed" --out healthy-repeat >healthy-repeat.jsonl
python3 "$here/score_repeat.py"
