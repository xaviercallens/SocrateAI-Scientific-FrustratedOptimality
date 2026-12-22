#!/bin/bash
# Stage B for F46 (cs, fcc, bcc) and F47 (cuprite, perovA/B/O): search WITH a pad, then cert_check_g on a strip of
# width 0.005. One job at a time, cores 4,5, after any running search.
# The pads come from an upper bound of the strip term E = sum |a(n)| n^-s1 ln n (s2-s1)/2 that the checker adds to the
# slack, using |a(n)| <= q_max r3(n): cs 0.0218, fcc 0.0386, bcc 0.0189, cuprite 0.0592, perovA 0.0581, perovB 0.1624,
# perovO 0.1468. The original F46/F47 certificates were produced with pad 0 and are rejected by the checker.
cd /mnt/data/xdev-cache/wt-certif/certmat
T=rust/frustopt/target/release/torus_g; K=rust/frustopt/target/release/cert_check_g
O=experiments/F46_F47_certify; mkdir -p $O/certs
while pgrep -x torus_g > /dev/null; do sleep 120; done
run() { mat=$1; s=$2; pad=$3
  s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
  echo "== $mat strip [$s1,$s2] pad $pad"
  taskset -c 4,5 nice -n 19 $T $mat 13 20000 $s $s 0.1 20000000 $pad $O/certs smooth o2
  f=$O/certs/cert_${mat}_$(printf '%.4f' $s).json
  if [ -f $f ]; then taskset -c 4,5 nice -n 19 $K $mat $f $s1 $s2 | tail -2; echo "check rc=${PIPESTATUS[0]}"; else echo "no certificate (search undecided)"; fi; }
{ for m in "cs 2.24 0.04" "bcc 2.31 0.04" "fcc 1.99 0.07" "cuprite 2.10 0.10" "perovA 2.45 0.10" "perovO 2.01 0.23" "perovB 1.97 0.25"; do set -- $m; run $1 $2 $3; done
} 2>&1 | tee $O/certify_output.txt
echo ALLDONE
