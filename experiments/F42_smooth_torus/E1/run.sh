#!/bin/bash
# F42, sequential and resumable; tag prereg/F42. Start it through the shared lock:
#   flock /mnt/data/xdev-cache/leech-olean/lean.lock experiments/F42_smooth_torus/E1/run.sh
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
T=rust/frustopt/target/release/torus; C=experiments/F42_smooth_torus/E1; PY=/mnt/data/xdev-cache/venv-arb/bin/python3
CORES=2,3; OUT=$C
if [ "$1" = "dry" ]; then CORES=4,5; OUT=$C/dry/e2e_a2; fi     # end-to-end dry run on one strip outside the claim (sigma 2.40)
mkdir -p $OUT/certs $OUT/verdicts
# addendum 2 gate: every unsound mutant of the checker must be caught on the dry certificate (sigma 2.40), else stop
DRYC=$C/dry/cert_cscl_2.400.json   # written before the 4-decimal file name; a regenerated one is cert_cscl_2.4000.json
[ -f $DRYC ] || { DRYC=$C/dry/cert_cscl_2.4000.json; [ -f $DRYC ] || taskset -c $CORES nice -n 19 $T cscl 13 20000 2.40 2.40 0.1 20000000 0.012 $C/dry smooth o2 > /dev/null; }
python3 -I repro/torus_partition_check.py --selftest && taskset -c $CORES nice -n 19 python3 -I $C/mutants.py $PY $DRYC || { echo "MUTANT GATE FAILED: not running any strip"; echo ALLDONE; exit 2; }
run() { mat=$1; pad=$2; s1=$3; s2=$4; mid=$5
  v=$OUT/verdicts/${mat}_${s1}_${s2}.txt; [ -s $v ] && grep -q "^rc=" $v && { echo "skip $mat [$s1,$s2] (verdict archived)"; return; }
  { echo "== $mat [$s1,$s2] search at $mid, pad $pad"
    taskset -c $CORES nice -n 19 $T $mat 13 20000 $mid $mid 0.1 20000000 $pad $OUT/certs smooth o2
    f=$OUT/certs/cert_${mat}_${mid}.json
    if [ -f $f ]; then sha256sum $f | sed "s|$PWD/||"; taskset -c $CORES nice -n 19 $PY -I $C/check_cert42.py $mat $f $s1 $s2; echo "rc=$?"
    else echo "$mat [$s1,$s2] SEARCH UNDECIDED (no certificate)"; echo "rc=search_undecided"; fi; } > $v 2>&1
  cat $v; }
if [ "$1" = "dry" ]; then run cscl 0.006 2.400 2.405 2.4025; TOP=$OUT/certs/cert_cscl_2.4025.json; TS="2.400 2.405"; else
for k in 10 9 8 7 6 5 4 3 2 1 0; do s1=$(python3 -c "print(f'{2.310+0.005*$k:.3f}')"); s2=$(python3 -c "print(f'{2.315+0.005*$k:.3f}')"); mid=$(python3 -c "print(f'{2.3125+0.005*$k:.4f}')"); run cscl 0.006 $s1 $s2 $mid; done
for k in 7 6 5 4 3 2 1 0; do s1=$(python3 -c "print(f'{2.170+0.005*$k:.3f}')"); s2=$(python3 -c "print(f'{2.175+0.005*$k:.3f}')"); mid=$(python3 -c "print(f'{2.1725+0.005*$k:.4f}')"); run zns 0.004 $s1 $s2 $mid; done
TOP=$OUT/certs/cert_cscl_2.3625.json; TS="2.360 2.365"; fi
f=$TOP
if [ -f $f ]; then echo "--- controls on the top cscl certificate"
  for m in --plant drop_leaf --sound; do taskset -c $CORES nice -n 19 $PY -I $C/check_cert42.py cscl $f $TS $m; echo "control $m rc=$?"; done
else echo "--- controls not run: no certificate for the top cscl strip"; fi
echo ALLDONE
