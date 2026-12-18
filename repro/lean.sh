#!/bin/bash
# Level 2 (default) and level 3 ("m3p"): build the Leech proofs with lake, check the axioms, replay through the kernel.
#   repro/lean.sh            M1-M4 and the frozen F1 statements
#   repro/lean.sh m3p        the same, then the 51 zeros (27 more files)
# Needs elan (https://github.com/leanprover/elan), git, network for the first run, python3. See REPRODUCE.md for the
# time, memory and disk used. LEAN_NUM_THREADS=1 (default here) builds one file at a time.
set -eu -o pipefail
cd "$(dirname "$0")/../lean"
export LEAN_NUM_THREADS="${LEAN_NUM_THREADS:-1}"
MODS="LeechCoeff LeechTau LeechM2b LeechZeta LeechHecke LeechZeroExist LeechEM LeechEncl LeechZero1 LeechM2d LeechM4 LeechZeros"
M3P="LeechZeroGen LeechZeroGen2 LeechTau170 LeechZeroGen3"
for x in A B C D E F G H I J M Z17 Z30 Z41 Z42 Z43 Z44 Z46 Z47 Z48 Z49 Z50; do M3P="$M3P LeechZeros51_$x"; done
M3P="$M3P LeechZeros51"
case "${1:-}" in
  "") AUDITS="Axioms";;
  m3p) MODS="$MODS $M3P"; AUDITS="Axioms AxiomsM3p";;
  *) echo "usage: repro/lean.sh [m3p]" >&2; exit 2;;
esac
TMP=$(mktemp -d); trap 'rm -r "$TMP"' EXIT

lean --version
[ -n "${SKIP_CACHE:-}" ] || lake exe cache get
for m in $MODS; do
  s=$(date +%s); lake build "FrustratedOptimality.$m" > "$TMP/build.log" 2>&1 || { cat "$TMP/build.log"; echo "FAIL  build $m"; exit 1; }
  if grep -q "declaration uses 'sorry'" "$TMP/build.log"; then cat "$TMP/build.log"; echo "FAIL  build $m uses sorry"; exit 1; fi
  echo "PASS  build $m  [$(( $(date +%s) - s )) s]"
done
python3 -I ../repro/scan_sources.py $MODS
for a in $AUDITS; do
  lake env lean "../repro/$a.lean" > "$TMP/axioms.log"
  python3 -I ../repro/check_axioms.py "../repro/$a.lean" "$TMP/axioms.log"
done
BIN="$(lean --print-prefix)/bin"     # leanchecker must be the one of the pinned version
for m in $MODS; do
  s=$(date +%s); PATH="$BIN:$PATH" lake env "$BIN/leanchecker" "FrustratedOptimality.$m" > "$TMP/lc.log" 2>&1 || { cat "$TMP/lc.log"; echo "FAIL  leanchecker $m"; exit 1; }
  echo "PASS  leanchecker $m  [$(( $(date +%s) - s )) s]"
done
# Information only: equal hashes mean a bit-for-bit identical build; a different processor, system or build route may
# change them without changing the proofs.
same=0; n=0
for m in $MODS; do
  n=$((n + 1)); h=$(python3 -I -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' ".lake/build/lib/lean/FrustratedOptimality/$m.olean")
  if grep -q "^$h  FrustratedOptimality/$m.olean$" ../repro/OLEAN_SHA256SUMS; then same=$((same + 1)); else echo "INFO  olean of $m differs from repro/OLEAN_SHA256SUMS"; fi
done
echo "INFO  $same/$n oleans identical bit for bit to the published ones"
echo "RESULT: ALL PASS"
