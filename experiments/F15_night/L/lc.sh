#!/bin/bash
# Compile one Lean file of the worktree against the pinned upstream build (Lean 4.34.1, Mathlib of qfenv,
# openai/math fd4aeeb2 = adc7f124 for the triangular files). Same LEAN_PATH as openai-math-src/build.sh, plus the
# prebuilt Triangular oleans (tri-olean-out) and this track's own olean dir (scratch/olean).
# Usage: lc.sh <file.lean> [Module.Name]
set -u
ulimit -v 16000000   # 4e6 and 8e6 fail: lean mmaps the Mathlib oleans (6.1 GB on disk); address space, not RSS
export ELAN_HOME=/mnt/data/home/xavkal/.elan
LEAN=/mnt/data/home/xavkal/.elan/toolchains/leanprover--lean4---v4.34.1/bin/lean
MP=/mnt/data/xdev-cache/lean-env/qfenv/.lake/packages
LP="$MP/mathlib/.lake/build/lib/lean:$MP/Cli/.lake/build/lib/lean:$MP/batteries/.lake/build/lib/lean:$MP/Qq/.lake/build/lib/lean:$MP/aesop/.lake/build/lib/lean:$MP/proofwidgets/.lake/build/lib/lean:$MP/importGraph/.lake/build/lib/lean:$MP/LeanSearchClient/.lake/build/lib/lean:$MP/plausible/.lake/build/lib/lean"
OUT=/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/L/scratch/olean
mkdir -p $OUT/Triangular
export LEAN_PATH="$LP:/mnt/data/xdev-cache/openai-math-src/build:$OUT"
ROOT=/mnt/data/xdev-cache/tri-d8/lean
ARGS=(-DautoImplicit=false --root=$ROOT -j1)
if [ $# -ge 2 ]; then
  f=$(echo $2 | tr . /)
  ARGS+=(-o $OUT/$f.olean -i $OUT/$f.ilean)
fi
s=$(date +%s)
taskset -c 2,3 nice -n 10 $LEAN "${ARGS[@]}" "$1"
rc=$?
echo "rc=$rc seconds=$(( $(date +%s) - s ))"
exit $rc
