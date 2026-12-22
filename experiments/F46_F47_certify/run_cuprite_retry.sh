#!/bin/bash
# Cuprite retry: pad 0.06 (just above the bound 0.0592 of the strip term), target 2.10 then 2.15. Run the checker only on a
# certificate the current search just produced (LL-38).
cd /mnt/data/xdev-cache/wt-certif/certmat
T=rust/frustopt/target/release/torus_g; K=rust/frustopt/target/release/cert_check_g; O=experiments/F46_F47_certify
mkdir -p $O/certs_retry
for s in 2.10 2.15; do
  s1=$(python3 -c "print(f'{$s-0.0025:.4f}')"); s2=$(python3 -c "print(f'{$s+0.0025:.4f}')")
  echo "== cuprite strip [$s1,$s2] pad 0.06"
  out=$(taskset -c 4,5 nice -n 19 $T cuprite 13 20000 $s $s 0.1 20000000 0.06 $O/certs_retry smooth o2); echo "$out"
  case "$out" in *CERT_NO_ZERO*) taskset -c 4,5 nice -n 19 $K cuprite $O/certs_retry/cert_cuprite_$(printf '%.4f' $s).json $s1 $s2 | tail -2; echo "check rc=${PIPESTATUS[0]}";;
                 *) echo "search UNDECIDED: checker not run";; esac
done
echo ALLDONE
