#!/bin/bash
# F44 W1/W2/W3 (prereg/F44). Search (torus_g) then interval check (cert_check_g, agy, gate G0 passed) on strips of
# width 0.005 centred on each rung. sigma_c = smallest rung whose strip is certified. Cores 4,5 when free, else 3.
cd /mnt/data/xdev-cache/wt-certif/f44-temoins
T=rust/frustopt/target/release/torus_g; K=/mnt/data/xdev-cache/wt-certif/agy/rust/frustopt/target/release/cert_check_g
O=experiments/F44_temoins/E123; mkdir -p $O/certs
CORES=4,5; pgrep -x torus_g >/dev/null && CORES=3
run() { mat=$1; s=$2; pad=$3
  s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
  echo "== $mat strip [$s1,$s2] search at $s pad $pad"
  taskset -c $CORES nice -n 19 $T $mat 13 20000 $s $s 0.1 20000000 $pad $O/certs smooth o2
  f=$O/certs/cert_${mat}_$(printf '%.4f' $s).json
  if [ -f $f ]; then taskset -c $CORES nice -n 19 $K $mat $f $s1 $s2; echo "check rc=$?"; else echo "no certificate"; fi; }
# Pads must exceed the strip term E = sum |a(n)| n^-s1 ln n (s2-s1)/2 that the checker adds to the slack; measured
# (N = 20000, strip width 0.005): cb2d E <= 0.033, cb2dshift E ~ 0.011, e8 E <= 0.154. A first run with pad 0.01
# produced searches that the checker then rejected (recorded in LOG.md).
{ for s in 1.50 1.45 1.40 1.35 1.30; do run cb2d $s 0.05; done
  for s in 4.60 4.55 4.50 4.45 4.40; do run e8 $s 0.25; done
  for s in 2.15 2.10 2.05 2.03; do run cb2dshift $s 0.03; done
  echo "== W2(a) soundness: search at sigma = 2.000 must stay UNDECIDED"
  taskset -c $CORES nice -n 19 $T cb2dshift 13 20000 2.000 2.000 0.1 20000000 0.03 $O/certs smooth o2
  echo "== W2(b) soundness: the best cb2dshift certificate must NOT certify a strip containing sigma = 2"
  for c in $O/certs/cert_cb2dshift_*.json; do echo "-- $c on [1.9950,2.0050]"; taskset -c $CORES nice -n 19 $K cb2dshift $c 1.9950 2.0050; echo "check rc=$?"; done
} 2>&1 | tee $O/w123_output.txt
echo ALLDONE
