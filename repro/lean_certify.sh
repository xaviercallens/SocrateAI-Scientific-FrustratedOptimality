#!/bin/bash
# repro/lean_certify.sh — recompile every Lean file of the 18-19 Dec 2026 rounds and FAIL on: a compiler error, `sorry`/`admit`/`native_decide`/new `axiom` in the source,
# or any axiom other than propext, Classical.choice, Quot.sound in a `#print axioms` line. Pin: Lean v4.34.0-rc2, Mathlib 85e3a25e00 (see lean/lc_leech.sh, which has the build recipe;
# on another machine set ELAN_HOME / package paths there). One build at a time (~7 GB RAM). Usage: bash repro/lean_certify.sh   (about 3 minutes)
set -u
cd "$(dirname "$0")/.."
export VMEM_KB=40000000          # decide +kernel needs thread stacks: the default 16 GB address-space cap makes it fail
OUTDIR=${OUTDIR:-/tmp/lean_certify}; mkdir -p "$OUTDIR"; mkdir -p ${LEAN_OLEAN_DIR:-/mnt/data/xdev-cache/leech-olean}/Harmonic ${LEAN_OLEAN_DIR:-/mnt/data/xdev-cache/leech-olean}/ArgBound
FILES=(
 "experiments/F18_beyond_lattices/lean/ArgCriterion.lean ArgCriterion"
 "lean/ArgBound/OnePrime.lean ArgBound.OnePrime"
 "lean/ArgBound/Criterion.lean ArgBound.Criterion"
 "lean/ArgBound/TailInt.lean ArgBound.TailInt"
 "lean/ArgBound/Q5.lean ArgBound.Q5"
 "lean/Harmonic/TwoLayer.lean Harmonic.TwoLayer"
 "lean/Harmonic/Checkerboard.lean Harmonic.Checkerboard"
 "lean/Harmonic/Triangular.lean Harmonic.Triangular"
 "lean/Harmonic/InfiniteZeros.lean Harmonic.InfiniteZeros"
 "lean/Harmonic/R3Summable.lean Harmonic.R3Summable"
 "lean/Harmonic/RelativeDensity.lean Harmonic.RelativeDensity"
 "lean/Harmonic/CrystalDensity.lean Harmonic.CrystalDensity"
 "lean/Harmonic/Chi3Mathlib.lean Harmonic.Chi3Mathlib"
 "lean/Harmonic/ZeroCount.lean Harmonic.ZeroCount"
 "lean/Harmonic/ZeroUpperBound.lean Harmonic.ZeroUpperBound"
 "lean/Harmonic/ZeroCountTwoSided.lean Harmonic.ZeroCountTwoSided"
 "lean/Harmonic/BohrPoint.lean Harmonic.BohrPoint"
 "experiments/PINCE/PA/BohrPointMutants.lean Harmonic.BohrPointMutants"
 "lean/Harmonic/BohrBridge.lean Harmonic.BohrBridge"
)
fail=0
for entry in "${FILES[@]}"; do
  set -- $entry; f=$1; m=$2
  [ -f "$f" ] || { echo "FAIL  $f (absent)"; fail=1; continue; }
  if grep -nE '(^|[^a-zA-Z_])(sorry|admit|native_decide)([^a-zA-Z_]|$)|^axiom ' "$f" | grep -v '^\S*:\s*--' | grep -vE ':\s*(/-|--|\*)' >/dev/null; then echo "FAIL  $f: forbidden token in source"; grep -nE '(^|[^a-zA-Z_])(sorry|admit|native_decide)([^a-zA-Z_]|$)|^axiom ' "$f" | head -3; fail=1; continue; fi
  ROOT=$PWD/$(dirname "$f") bash lean/lc_leech.sh "$f" "$m" > "$OUTDIR/$m.out" 2>&1; rc=$?
  [ $f = experiments/F18_beyond_lattices/lean/ArgCriterion.lean ] || true
  bad=$(grep "depends on axioms" "$OUTDIR/$m.out" | grep -vE "depends on axioms: \[(propext|Classical.choice|Quot.sound)(, (propext|Classical.choice|Quot.sound))*\]$")
  n=$(grep -c "depends on axioms" "$OUTDIR/$m.out")
  want=$(grep -c '^#print axioms' "$f")
  # R-1 (V2 report of 2026-12-20): a missing compiler (rc 127) used to print OK. Now rc must be 0 (an olean write
  # failure alone is tolerated) and every #print axioms line of the source must appear in the output.
  if [ "$rc" != 0 ] && ! { grep -q "failed to write" "$OUTDIR/$m.out" && ! grep -v "failed to write" "$OUTDIR/$m.out" | grep -q "error"; }; then echo "FAIL  $f: rc=$rc"; tail -3 "$OUTDIR/$m.out"; fail=1
  elif [ "$n" -lt 1 ] || [ "$n" != "$want" ]; then echo "FAIL  $f: $n axiom lines in the output, $want #print axioms in the source"; fail=1
  elif grep -q "error" "$OUTDIR/$m.out" && ! grep -q "failed to write" "$OUTDIR/$m.out"; then echo "FAIL  $f: compiler error"; grep -m3 error "$OUTDIR/$m.out"; fail=1
  elif [ -n "$bad" ]; then echo "FAIL  $f: non-standard axioms"; echo "$bad"; fail=1
  else echo "OK    $f  ($n #print axioms lines, standard axioms only)  $(grep rc= "$OUTDIR/$m.out" | tail -1)"; fi
done
[ $fail = 0 ] && echo "ALL OK" || { echo "FAILED"; exit 1; }
