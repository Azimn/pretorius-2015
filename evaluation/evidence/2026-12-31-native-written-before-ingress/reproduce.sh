#!/bin/sh
set -eu
here=/tmp/nativerun/arts/evaluation/evidence/2026-12-31-native-stale-written-guard
cd /tmp/nativerun
# Precondition: clean pinned native, original tower and parent arts checkouts.
test "$(git -C native rev-parse HEAD)" = 027d9f49582f3512c3b77f73ce8d25523a077a3d
test "$(git -C tower rev-parse HEAD)" = 2e2ffb0658dea77da4b6cece1b783ad236bf30ff
git -C arts merge-base --is-ancestor c98b6a5215403886cdbb34fab58457331648380f HEAD
test "$(sha256sum sqlite-amalgamation-3460100/sqlite3.h | cut -d' ' -f1)" = 89b62c671c5964e137409ce034941b7b05a3af2c9875aba41f47f9483d0c2515
for patch in 2026-12-30-native-departure/full-native-departure.patch 2026-12-30-native-account-departure/account-departure.patch 2026-12-30-native-contrasted-intention/stay-destination.patch 2026-12-30-native-purpose-pending-act/purpose.patch 2026-12-30-native-account-uncertainty/account-uncertainty.patch 2026-12-30-native-uncertainty-end-to-end/normalize-native.patch 2026-12-31-native-pending-expression-guard/pending-guard.patch 2026-12-31-native-repeated-observation/repeat-observation.patch 2026-12-31-native-prior-observation/prior-observation.patch 2026-12-31-native-bounded-observations/bounded-observations.patch; do
 git -C native apply "/tmp/nativerun/arts/evaluation/evidence/$patch"
done
rt=/tmp/nativerun/native/research/minimus/runtime
e=/tmp/nativerun/arts/evaluation/evidence
mkdir -p "$rt/donor"
cp "$e/2026-12-29-native-opinions/opinions.h" "$e/2026-12-29-native-opinions/bank.inc" "$rt/donor/"
cp "$e/2026-12-30-native-reason-supplement/opinions.c" "$rt/donor/"
flags=$(sed -n 's/^flags="\(.*\)"$/\1/p' "$e/2026-12-31-native-pending-expression-guard/reproduce.sh" | sed 's|\$headers|/tmp/nativerun/sqlite-amalgamation-3460100|g')
(cd "$rt"; make -j2 PCRE2_MODE=system BUILD_DIR=build-tworpt CPPFLAGS="$flags -DMINIMUS_PRETORIUS_PENDING_EXPRESSION_GUARD -DMINIMUS_PRETORIUS_REPEAT_OBSERVATION_CONTEXT -DMINIMUS_PRETORIUS_PRIOR_OBSERVATION_CONTEXT" SQLITE_LIBS='-l:libsqlite3.so.0 donor/opinions.c' all)
mkdir /tmp/nativerun/hosttest
python3 "$here/seed.py" >/tmp/nativerun/hosttest/seed.log
cp "$rt/tower_provider/tower_lifecycle.js" "$rt/tower_provider/tower_lifecycle.baseline.js"
git -C native apply "$here/stale-written-guard.patch"
git -C native apply "$e/2026-12-31-native-written-crash-recovery/acknowledged-sink.patch"
cp "$rt/tower_provider/tower_lifecycle.js" "$rt/tower_provider/tower_lifecycle.previous.js"
git -C native apply "$e/2026-12-31-native-written-before-ingress/recover-before-ingress.patch"
python3 "$e/2026-12-31-native-written-before-ingress/probe.py"
(cd "$rt"; python3 test_reply_binding.py; python3 test_reply_candidate.py certified_situated.h; MINIMUS_TOWER_ROOT=/tmp/nativerun/tower node --test tower_provider/test_tower_host_guard.js tower_provider/test_tower_read_provider.js tower_provider/test_tower_source_progress.js)
