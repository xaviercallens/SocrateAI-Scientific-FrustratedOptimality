#!/usr/bin/env bash
# Reproducible command log for agy cross-model audit of test_tail_assembly.py (v2)
# Commit audited: 4598340070e2b4e729a209511a8c731be5986011 (agora/claude/v3-followup2)
# Policy: light jobs only, strictly one at a time, pinned to core 4 (taskset -c 4 nice -n 19)
set -euo pipefail

REPO="CHECKOUT"
OUT="OUT"
PY="PYTHON_ARB"
SCRIPT="$REPO/experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py"
REF="$REPO/experiments/F45_alignement_cscl_zns/B/test_tail_assembly_output.txt"

cd "$REPO"

# Task 1: Run both modes of test_tail_assembly.py v2 and compare against committed output
taskset -c 4 nice -n 19 "$PY" -I "$SCRIPT" > "$OUT/01a_mode_default.txt" 2>&1
taskset -c 4 nice -n 19 "$PY" -I "$SCRIPT" mutants > "$OUT/01b_mode_mutants.txt" 2>&1
diff -u "$REF" "$OUT/01b_mode_mutants.txt"

# Task 2: Replay original V3c_agy mutants M1..M4 verbatim on v2
taskset -c 4 nice -n 19 "$PY" -I "$OUT/replay_m1_m4_on_v2.py" > "$OUT/02_replay_m1_m4.log" 2>&1

# Task 3: Critical mathematical audit and independent 2000-bit q-series + GL slack check
taskset -c 4 nice -n 19 "$PY" -I "$OUT/audit_v2_math_and_slacks.py" > "$OUT/03_audit_v2_math_and_slacks.log" 2>&1

# Task 4: Evaluate new lam_coeffs mutants N1..N7 on v2 and in the F45 window
taskset -c 4 nice -n 19 "$PY" -I "$OUT/test_new_mutants_v2.py" > "$OUT/04_new_mutants_v2.log" 2>&1

# Supplemental precision & per-term F45 right-strip checks for Tasks 3 & 4
taskset -c 4 nice -n 19 "$PY" -I "$OUT/supplemental_checks.py" > "$OUT/05_supplemental_checks.log" 2>&1
