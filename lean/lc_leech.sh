#!/bin/bash
# lean/lc_leech.sh <file.lean> [Module.Name]
# Build recipe of lean/ROADMAP_LEECH.md section 1 (repo pin: Lean v4.34.0-rc2, Mathlib 85e3a25e00).
# ROOT=<dir>/lean overrides the --root directory (default: this repo), e.g. to build from a fresh clone.
# No lake (root fs full). One build at a time (~7 GB RAM). Oleans and logs go to /mnt/data.
set -u
ulimit -v ${VMEM_KB:-16000000} # address-space cap (lean mmaps 6 GB of oleans); the M3' files were built with VMEM_KB=40000000
export ELAN_HOME=/mnt/data/home/xavkal/.elan
LEAN=$ELAN_HOME/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean
P=/mnt/data/home/xavkal/lake_packages
LP=$P/mathlib/.lake/build/lib/lean:$P/batteries/.lake/build/lib/lean:$P/Qq/.lake/build/lib/lean
LP=$LP:$P/aesop/.lake/build/lib/lean:$P/proofwidgets/.lake/build/lib/lean:$P/importGraph/.lake/build/lib/lean
LP=$LP:$P/LeanSearchClient/.lake/build/lib/lean:$P/plausible/.lake/build/lib/lean
OUT=/mnt/data/xdev-cache/leech-olean          # our own oleans, outside the repo and outside /
mkdir -p $OUT/FrustratedOptimality $OUT/logs
export LEAN_PATH=$LP:$OUT
ROOT=${ROOT:-/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/lean}   # override for a fresh clone: ROOT=<clone>/lean
ARGS=(-DautoImplicit=false --root=$ROOT -j1)
if [ $# -ge 2 ]; then f=$(echo $2 | tr . /); ARGS+=(-o $OUT/$f.olean -i $OUT/$f.ilean); fi
s=$(date +%s)
taskset -c 2,3 nice -n 19 $LEAN "${ARGS[@]}" "$1"; rc=$?
echo "rc=$rc seconds=$(( $(date +%s) - s ))"; exit $rc
