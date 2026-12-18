#!/bin/bash
# Run every mutant built by make_mutants.py, one at a time, on cores 2,3; record exit code and the last lines.
# Usage: run_mutants.sh <mutant_root> <out_dir>
ROOT=$1; OUT=$2; mkdir -p "$OUT"
PY=/mnt/data/xdev-cache/venv-arb/bin/python3
for d in "$ROOT"/M*; do
  n=$(basename "$d")
  taskset -c 2,3 nice -n 19 timeout 600 $PY -I "$d/experiments/F18_beyond_lattices/E8/f18_e8.py" "$OUT/$n.json" > "$OUT/$n.txt" 2>&1
  echo "rc=$?" >> "$OUT/$n.txt"
  echo "$n $(tail -1 "$OUT/$n.txt") $(grep -E 'FAIL|VERDICTS|NO VERDICT' "$OUT/$n.txt" | tr '\n' ' ')"
done
