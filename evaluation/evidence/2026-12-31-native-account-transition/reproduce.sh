#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
native=$(realpath "$1"); headers=$(realpath "$2"); seed=$(realpath "$3"); out=$(realpath -m "$4")
parent=$(dirname "$here")
mkdir "$out"
for p in 2026-12-30-native-departure/full-native-departure.patch 2026-12-30-native-account-departure/account-departure.patch 2026-12-30-native-contrasted-intention/stay-destination.patch 2026-12-30-native-purpose-pending-act/purpose.patch 2026-12-30-native-account-uncertainty/account-uncertainty.patch 2026-12-30-native-uncertainty-end-to-end/normalize-native.patch 2026-12-31-native-pending-expression-guard/pending-guard.patch 2026-12-31-native-repeated-observation/repeat-observation.patch 2026-12-31-native-prior-observation/prior-observation.patch 2026-12-31-native-bounded-observations/bounded-observations.patch; do
 git -C "$native" apply "$parent/$p"
done
rt="$native/research/minimus/runtime"
mkdir "$rt/donor"
cp "$parent/2026-12-29-native-opinions/opinions.h" "$parent/2026-12-29-native-opinions/bank.inc" "$rt/donor/"
cp "$parent/2026-12-30-native-reason-supplement/opinions.c" "$rt/donor/"
flags=$(sed -n 's/^flags="\(.*\)"$/\1/p' "$parent/2026-12-31-native-pending-expression-guard/reproduce.sh" | sed "s|\$headers|$headers|g")
flags="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD -DMINIMUS_PRETORIUS_REPEAT_OBSERVATION_CONTEXT -DMINIMUS_PRETORIUS_PRIOR_OBSERVATION_CONTEXT"
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-tworpt CPPFLAGS="$flags" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all)
git -C "$native" apply "$here/account-transition.patch"
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-accountnext CPPFLAGS="$flags -DMINIMUS_PRETORIUS_ACCOUNT_TRANSITION" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all; python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h)
cd "$out"
MODE=ordinary FIXTURE="$here/fixture.json" INIT_ARM=tworpt ARMS=tworpt python3 "$here/probe.py" --root "$native" --tower "$seed" --out baseline >baseline.jsonl &
p1=$!
MODE=ordinary FIXTURE="$here/fixture.json" INIT_ARM=accountnext ARMS=accountnext python3 "$here/probe.py" --root "$native" --tower "$seed" --out candidate >candidate.jsonl &
p2=$!
wait "$p1"; wait "$p2"
python3 "$here/score.py"
