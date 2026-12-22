#!/bin/bash
# F46 stage X: target then exploratory ladder (steps 0.05) until the first UNDECIDED; one job at a time, cores 4,5.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality; T=rust/frustopt/target/release/torus_g; O=experiments/F46_non_charges/X; mkdir -p $O/certs
for m in "cs 2.24" "bcc 2.31" "fcc 1.99"; do set -- $m; s=$2
  while :; do line=$(taskset -c 4,5 nice -n 19 $T $1 13 20000 $s $s 0.1 20000000 0.0 $O/certs smooth o2); echo "$line" | tee -a $O/search.txt
    echo "$line" | grep -q CERT_NO_ZERO || break; s=$(python3 -c "print(f'{$s-0.05:.2f}')"); python3 -c "import sys; sys.exit(0 if $s>1.55 else 1)" || break; done
done; echo ALLDONE
