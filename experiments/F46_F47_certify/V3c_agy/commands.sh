#!/usr/bin/env bash
# Exact commands executed during independent cross-family verification (2026-12-23)
# Working directory: CHECKOUT (HEAD = 970c206c61fc1d2a6ca951a79e36fc8e83c17f59)
# Resource policy: ONE heavy job at a time, pinned to cores 4,5 ("taskset -c 4,5 nice -n 19")
# Output directory: OUT=OUT

OUT=OUT
PY=PYTHON_ARB

# --- Task 1: Git diff inspection & Rust release build + unit tests -> 01_build_and_diff.log ---
git rev-parse HEAD origin/main origin/main^1 main
git diff origin/main -- rust/
git diff 5ce3629..HEAD -- rust/
(cd rust/frustopt && taskset -c 4,5 nice -n 19 cargo build --release --locked --bin torus_g --bin cert_check_g)
(cd rust/frustopt && taskset -c 4,5 nice -n 19 cargo test --release --locked)

# --- Task 2a: Bohr-torus search replay & SHA-256 -> 02_torus_g_search.log, cert_cuprite_2.1000.sha256 ---
mkdir -p "$OUT/cup210w"
nohup /usr/bin/time -p taskset -c 4,5 nice -n 19 \
  rust/frustopt/target/release/torus_g cuprite 13 20000 2.10 2.10 0.1 20000000 0.00741 "$OUT/cup210w" smooth o2 \
  >> "$OUT/02_torus_g_search.log" 2>&1
sha256sum "$OUT/cup210w/cert_cuprite_2.1000.json" | tee "$OUT/cert_cuprite_2.1000.sha256"

# --- Task 2b: Interval checker replay on [2.0975, 2.1025] -> 03_cert_check_g.log ---
nohup /usr/bin/time -p taskset -c 4,5 nice -n 19 \
  rust/frustopt/target/release/cert_check_g cuprite "$OUT/cup210w/cert_cuprite_2.1000.json" 2.0975 2.1025 \
  >> "$OUT/03_cert_check_g.log" 2>&1

# --- Task 4: Negative controls + --sound + cleanup of 202 MB cert -> 04_negative_controls.log, 04b_deleted_leaf_normal_mode.log ---
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/cup210w/cert_cuprite_2.1000.json" 1.9975 2.0025
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/cup210w/cert_cuprite_2.1000.json" 2.0950 2.1050
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/cup210w/cert_cuprite_2.1000.json" 2.0975 2.1025 drop_leaf
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/cup210w/cert_cuprite_2.1000.json" 2.0975 2.1025 --sound
rm -rf "$OUT/cup210w"   # remove 202 MB certificate immediately after hashing & checking

# Physical 1-leaf JSON deletion tested in Mode::Normal (without drop_leaf flag) on temporary cuprite 2.15 cert:
mkdir -p "$OUT/tmp_mut_check"
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/torus_g cuprite 13 20000 2.15 2.15 0.1 20000000 0.00575 "$OUT/tmp_mut_check" smooth o2
"$PY" -I -c 'import json,sys; d=json.load(open(sys.argv[1])); d["leaves"].pop(len(d["leaves"])//2); json.dump(d,open(sys.argv[2],"w"),separators=(",",":"))' \
  "$OUT/tmp_mut_check/cert_cuprite_2.1500.json" "$OUT/tmp_mut_check/cert_cuprite_2.1500_del1.json"
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/tmp_mut_check/cert_cuprite_2.1500.json" 2.1475 2.1525
taskset -c 4,5 nice -n 19 rust/frustopt/target/release/cert_check_g cuprite "$OUT/tmp_mut_check/cert_cuprite_2.1500_del1.json" 2.1475 2.1525
rm -rf "$OUT/tmp_mut_check"

# --- Task 3: Independent 256-bit Arb slack & pad recomputation -> 05_recompute_slack_arb.log ---
taskset -c 4,5 nice -n 19 "$PY" -I "$OUT/recompute_slack_arb.py"

# --- Task 5: F45 test_tail_assembly.py, mutants, and adversarial mutant audit -> 06_f45_tail_assembly.log, 06b_l2_vs_linf_slack.log ---
taskset -c 4,5 nice -n 19 "$PY" -I experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py
taskset -c 4,5 nice -n 19 "$PY" -I experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py mutants
taskset -c 4,5 nice -n 19 "$PY" -I "$OUT/audit_tail_assembly.py"
