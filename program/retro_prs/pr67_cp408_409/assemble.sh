#!/bin/bash
# Build the single compilation unit used for the non-vacuity check: imports of both CP-409 files (deduplicated),
# then both bodies unchanged, then Witnesses409.lean. Usage: bash assemble.sh > W409.lean
F=computations/formal/cp409; H=$(dirname "$0")
cd "$(git -C "$H" rev-parse --show-toplevel)"
cat $F/CubicCoveringArithmetic.lean $F/EndpointHeightBudget.lean | grep '^import' | sort -u
grep -v '^import' $F/CubicCoveringArithmetic.lean; grep -v '^import' $F/EndpointHeightBudget.lean
cat "$H/Witnesses409.lean"
