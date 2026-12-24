#!/bin/bash
# Build the single compilation unit used for the non-vacuity check: imports of both CP-409 files (deduplicated),
# then both bodies with only their import and '#print axioms' lines removed (so that the unit prints the witness lines only),
# then Witnesses409.lean. Usage, from the repository root or from this directory: bash <path>/assemble.sh > W409.lean
set -euo pipefail
F=computations/formal/cp409
H="$(cd "$(dirname "$0")" && pwd)"
cd "$(git -C "$H" rev-parse --show-toplevel)"
cat "$F/CubicCoveringArithmetic.lean" "$F/EndpointHeightBudget.lean" | grep '^import' | sort -u
grep -Ev '^(import|#print axioms)' "$F/CubicCoveringArithmetic.lean"
grep -Ev '^(import|#print axioms)' "$F/EndpointHeightBudget.lean"
cat "$H/Witnesses409.lean"
