#!/usr/bin/env bash
# Exact sequence of commands executed for the independent V3 follow-up replay (F44b: W3 e8 4.45 & W2 cb2dshift 2.05).
# Environment: CHECKOUT (detached HEAD at origin/main = 5ce3629d32f10ae501061ade5c16c6f29441d53f)
# Resource policy: strictly sequential (ONE job at a time), pinned to CPU core 3 with `taskset -c 3 nice -n 19`.
set -euo pipefail

REPO=CHECKOUT
OUT=OUT
T="$REPO/rust/frustopt/target/release/torus_g"
K="$REPO/rust/frustopt/target/release/cert_check_g"

cd "$REPO"
mkdir -p "$OUT/certs" "$OUT/logs"

# 1. Source SHA-256 hashes & single-job release build on CPU core 3
sha256sum rust/frustopt/src/bin/torus_g.rs rust/frustopt/src/bin/cert_check_g.rs rust/frustopt/src/interval.rs rust/frustopt/Cargo.toml rust/frustopt/Cargo.lock
(cd rust/frustopt && CARGO_BUILD_JOBS=1 taskset -c 3 nice -n 19 cargo build --release --bin torus_g --bin cert_check_g)
sha256sum "$T" "$K"

# 2. Rung (1) — W3: e8, sigma = 4.45, strip [4.4475, 4.4525], pad = 0.25
rm -f "$OUT/certs/cert_e8_4.4500.json"
nohup taskset -c 3 nice -n 19 "$T" e8 13 20000 4.45 4.45 0.1 20000000 0.25 "$OUT/certs" smooth o2 \
  > "$OUT/logs/01_w3_e8_445_search.log" 2>&1 </dev/null &
wait $!
taskset -c 3 nice -n 19 sha256sum "$OUT/certs/cert_e8_4.4500.json"
nohup taskset -c 3 nice -n 19 "$K" e8 "$OUT/certs/cert_e8_4.4500.json" 4.4475 4.4525 \
  > "$OUT/logs/03_w3_e8_445_check.log" 2>&1 </dev/null &
wait $!

# 3a. Negative controls on W3 certificate (shifted strip [4.3975, 4.4025] -> rc=1; deleted-leaf JSON mutant -> rc=2)
set +e
taskset -c 3 nice -n 19 "$K" e8 "$OUT/certs/cert_e8_4.4500.json" 4.3975 4.4025
MUT_W3="$OUT/certs/tmp_mutant_drop1_e8_4.4500.json"
taskset -c 3 nice -n 19 python3 -c '
import sys
data = open(sys.argv[1], "rb").read()
end_leaves = data.rfind(b"]}")
prev_leaf_sep = data.rfind(b",[", 0, end_leaves)
open(sys.argv[2], "wb").write(data[:prev_leaf_sep] + data[end_leaves:])
' "$OUT/certs/cert_e8_4.4500.json" "$MUT_W3"
taskset -c 3 nice -n 19 "$K" e8 "$MUT_W3" 4.4475 4.4525
rm -f "$MUT_W3"
set -e

# 4. Rung (2) — W2: cb2dshift, sigma = 2.05, strip [2.0475, 2.0525], pad = 0.03
rm -f "$OUT/certs/cert_cb2dshift_2.0500.json"
nohup taskset -c 3 nice -n 19 "$T" cb2dshift 13 20000 2.05 2.05 0.1 20000000 0.03 "$OUT/certs" smooth o2 \
  > "$OUT/logs/05_w2_cb2dshift_205_search.log" 2>&1 </dev/null &
wait $!
taskset -c 3 nice -n 19 sha256sum "$OUT/certs/cert_cb2dshift_2.0500.json"
nohup taskset -c 3 nice -n 19 "$K" cb2dshift "$OUT/certs/cert_cb2dshift_2.0500.json" 2.0475 2.0525 \
  > "$OUT/logs/07_w2_cb2dshift_205_check.log" 2>&1 </dev/null &
wait $!

# 5. Negative controls on W2 certificate (shifted strip [1.9950, 2.0050] containing Re(s)=2 -> rc=1; deleted-leaf JSON mutant -> rc=2)
set +e
taskset -c 3 nice -n 19 "$K" cb2dshift "$OUT/certs/cert_cb2dshift_2.0500.json" 1.9950 2.0050
MUT_W2="$OUT/certs/tmp_mutant_drop1_cb2dshift_2.0500.json"
taskset -c 3 nice -n 19 python3 -c '
import sys
data = open(sys.argv[1], "rb").read()
end_leaves = data.rfind(b"]}")
prev_leaf_sep = data.rfind(b",[", 0, end_leaves)
open(sys.argv[2], "wb").write(data[:prev_leaf_sep] + data[end_leaves:])
' "$OUT/certs/cert_cb2dshift_2.0500.json" "$MUT_W2"
taskset -c 3 nice -n 19 "$K" cb2dshift "$MUT_W2" 2.0475 2.0525
rm -f "$MUT_W2"
set -e

# 6. Delete certificate JSON files only if they exceed 200 MB (200,000,000 bytes)
for f in "$OUT/certs/cert_e8_4.4500.json" "$OUT/certs/cert_cb2dshift_2.0500.json"; do
  if [ -f "$f" ] && [ "$(stat -c '%s' "$f")" -gt 200000000 ]; then
    rm -f "$f"
  fi
done

# 7. Independent 65-digit radix-10 Python Decimal cross-check of all printed intervals
taskset -c 3 nice -n 19 python3 -I "$OUT/check_independent_50dps.py"
