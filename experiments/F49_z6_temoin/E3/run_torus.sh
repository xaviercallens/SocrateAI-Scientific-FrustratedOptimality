#!/bin/bash
# F49 P4/P5/C3/C4 (prereg/F49). Search (torus_g) then interval check (cert_check_g) on strips of width 0.005 centred on
# each rung, as experiments/F44_temoins/E123/run_w123.sh. Both binaries are built from this commit. One job at a time.
# Usage: E3/run_torus.sh <cores>      from the repository root; output appended to E3/torus_output.txt
set -u
CORES=${1:-4,5}
T=rust/frustopt/target/release/torus_g; K=rust/frustopt/target/release/cert_check_g
O=experiments/F49_z6_temoin/E3; mkdir -p $O/certs
# Staleness guard (LL-38): the checker runs ONLY when this very search printed CERT_NO_ZERO and wrote its file.
run() { mat=$1; m=$2; s=$3; pad=$4; LAST_RC=9
  s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
  d=$O/certs/M$m; mkdir -p $d
  echo "== $mat M=$m strip [$s1,$s2] search at $s pad $pad"
  out=$(taskset -c $CORES nice -n 19 $T $mat $m 20000 $s $s 0.1 20000000 $pad $d smooth o2)
  echo "$out"
  f=$d/cert_${mat}_$(printf '%.4f' $s).json
  case "$out" in
    *CERT_NO_ZERO*) if [ -f "$f" ]; then taskset -c $CORES nice -n 19 $K $mat "$f" $s1 $s2; LAST_RC=$?; echo "check rc=$LAST_RC"
                    else echo "search said CERT_NO_ZERO but wrote no certificate: not checked"; fi ;;
    *) echo "search UNDECIDED: no fresh certificate, checker not run (an older file of this name is ignored)" ;;
  esac; }
{
  echo "sources: $(sha256sum rust/frustopt/src/bin/torus_g.rs rust/frustopt/src/bin/cert_check_g.rs | awk '{print substr($1,1,16), $2}' | tr '\n' ' ')"
  echo "== C4 regression: e8 strip [4.5975,4.6025], pad 0.25 (reference: F44 E123/w123_output.txt, nodes=106543, leaves=53272)"
  run e8 13 4.60 0.25
  echo "== P4 ladder, M = 13"
  for s in 3.90 3.85 3.80 3.75 3.70; do run z6alt 13 $s 0.20; done
  echo "== C3 mutants of the checker on the z6alt certificates of the ladder (each must be refused)"
  for c in $O/certs/M13/cert_z6alt_*.json; do [ -f "$c" ] || continue
    s=$(basename $c .json | sed 's/cert_z6alt_//'); s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
    for mode in --plant drop_leaf; do echo "-- $c $mode"; o=$(taskset -c $CORES nice -n 19 $K z6alt $c $s1 $s2 $mode 2>&1); rc=$?
      echo "$o" | grep -E 'C1_complete_tree|C3_planted|certified=' ; echo "check rc=$rc"; done
  done
  echo "== P5(a): search at sigma = 3.4714 (just below sigma*) must stay UNDECIDED"
  taskset -c $CORES nice -n 19 $T z6alt 13 20000 3.4714 3.4714 0.1 20000000 0.20 $O/certs/M13 smooth o2
  echo "== P5(b): no certificate of the ladder may certify a strip that contains sigma* or the real part of a certified zero"
  for c in $O/certs/M13/cert_z6alt_3.[789]*.json; do [ -f "$c" ] || continue
    for st in "3.4690 3.4740" "3.3852 3.3902" "3.3124 3.3174"; do echo "-- $c on [$st]"; o=$(taskset -c $CORES nice -n 19 $K z6alt $c $st 2>&1); rc=$?
      echo "$o" | tail -1; echo "check rc=$rc"; done
  done
  echo "== P4 secondary (exploratory, no criterion): M = 19"
  run z6alt 19 3.75 0.20
  if [ "$LAST_RC" = 0 ]; then run z6alt 19 3.70 0.20; else echo "M = 19 at 3.75 not certified: 3.70 not tried"; fi
  ( cd $O/certs && find . -name '*.json' | sort | xargs -r sha256sum ) > $O/certs_sha256.txt
  echo ALLDONE
} 2>&1 | tee -a $O/torus_output.txt
