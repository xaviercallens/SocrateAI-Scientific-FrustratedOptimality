#!/bin/bash
# F49, second torus run (addendum 1, tag prereg/F49-a1). Same as run_torus.sh with LC_ALL=C (the first script failed
# on printf under a French LC_NUMERIC), the extended ladder, per-rung caps, and the floor probes.
# Usage: E3/run_torus2.sh <cores>      from the repository root; output appended to E3/torus_output_run2.txt
set -u
export LC_ALL=C
CORES=${1:-4,5}
T=rust/frustopt/target/release/torus_g; K=rust/frustopt/target/release/cert_check_g
O=experiments/F49_z6_temoin/E3; mkdir -p $O/certs2
# Staleness guard (LL-38): fresh certificate directory certs2/, and the checker runs ONLY when this very search
# printed CERT_NO_ZERO and its file exists.
run() { mat=$1; m=$2; s=$3; pad=$4; cap=$5; LAST_RC=9
  s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
  d=$O/certs2/M$m; mkdir -p $d
  echo "== $mat M=$m strip [$s1,$s2] search at $s pad $pad cap $cap"
  out=$(taskset -c $CORES nice -n 19 $T $mat $m 20000 $s $s 0.1 $cap $pad $d smooth o2)
  echo "$out"
  f=$d/cert_${mat}_$(printf '%.4f' $s).json
  case "$out" in
    *CERT_NO_ZERO*) if [ -f "$f" ]; then taskset -c $CORES nice -n 19 $K $mat "$f" $s1 $s2; LAST_RC=$?; echo "check rc=$LAST_RC"
                    else echo "search said CERT_NO_ZERO but the file $f is missing: not checked"; fi ;;
    *) echo "search UNDECIDED: no certificate, checker not run" ;;
  esac; }
{
  echo "sources: $(sha256sum rust/frustopt/src/bin/torus_g.rs rust/frustopt/src/bin/cert_check_g.rs | awk '{print substr($1,1,16), $2}' | tr '\n' ' ')"
  echo "== C4 regression: e8 strip [4.5975,4.6025], pad 0.25 (reference: F44 E123/w123_output.txt, nodes=106543, terms=733, leaves=53272, slack 1.819757, worst lower bound 0.0023981738)"
  run e8 13 4.60 0.25 20000000
  echo "== P4 ladder, M = 13 (stops at the first rung not certified by search + checker)"
  # Pad rule (addendum 1): a rung whose search succeeds but whose certificate the checker refuses (rc 1) is repeated
  # with the next pad of 0.20, 0.35, 0.50. An UNDECIDED search (LAST_RC 9) is not repeated.
  for s in 3.90 3.85 3.80 3.75 3.70 3.65; do cap=20000000; [ $s = 3.65 ] && cap=4000000
    for pad in 0.20 0.35 0.50; do run z6alt 13 $s $pad $cap; [ "$LAST_RC" = 1 ] || break; done
    if [ "$LAST_RC" != 0 ]; then echo "ladder stops at $s"; break; fi; done
  echo "== C3 mutants of the checker on the z6alt certificates (each must be refused)"
  for c in $O/certs2/M13/cert_z6alt_*.json; do [ -f "$c" ] || continue
    s=$(basename $c .json | sed 's/cert_z6alt_//'); s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
    for mode in --plant drop_leaf; do echo "-- $c $mode"; o=$(taskset -c $CORES nice -n 19 $K z6alt $c $s1 $s2 $mode 2>&1); rc=$?
      echo "$o" | grep -E 'C1_complete_tree|C3_planted|certified=' ; echo "check rc=$rc"; done
  done
  echo "== P5(a) restated: probe at sigma = 3.4714, cap 200000 (a centre value below the slack excludes any certificate)"
  taskset -c $CORES nice -n 19 $T z6alt 13 20000 3.4714 3.4714 0.1 200000 0.20 $O/certs2/M13 smooth o2
  echo "== P5(b): no certificate of the ladder may certify a strip that contains sigma* or the real part of a certified zero"
  for c in $O/certs2/M13/cert_z6alt_3.[6789]*.json; do [ -f "$c" ] || continue
    for st in "3.4690 3.4740" "3.3852 3.3902" "3.3124 3.3174"; do echo "-- $c on [$st]"; o=$(taskset -c $CORES nice -n 19 $K z6alt $c $st 2>&1); rc=$?
      echo "$o" | tail -1; echo "check rc=$rc"; done
  done
  echo "== floor probes (tier X): cap 200000, pad 0.20, smooth + o2; certificates, if any, are not used"
  mkdir -p $O/certs2/probe
  for m in 13 19; do for s in 3.65 3.60 3.55 3.50; do echo "-- probe M=$m"; taskset -c $CORES nice -n 19 $T z6alt $m 20000 $s $s 0.1 200000 0.20 $O/certs2/probe smooth o2; done; done
  ( cd $O/certs2 && find . -name '*.json' | sort | xargs -r sha256sum ) > $O/certs2_sha256.txt
  echo ALLDONE
} 2>&1 | tee -a $O/torus_output_run2.txt
