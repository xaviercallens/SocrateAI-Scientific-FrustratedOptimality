#!/bin/bash
# F47 stage X: target then exploratory ladder (0.05) until the first UNDECIDED; one job at a time, cores 4,5. Certificates outside git.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality; T=rust/frustopt/target/release/torus_g; O=experiments/F47_cristaux_charges/X; mkdir -p $O/certs
for m in "cuprite 2.10" "perovA 2.45" "perovB 1.97" "perovO 2.01"; do set -- $m; s=$2
  while :; do line=$(taskset -c 4,5 nice -n 19 $T $1 13 20000 $s $s 0.1 20000000 0.0 $O/certs smooth o2); echo "$line" | tee -a $O/search.txt
    echo "$line" | grep -q CERT_NO_ZERO || break; s=$(python3 -c "print(f'{$s-0.05:.2f}')"); python3 -c "import sys; sys.exit(0 if $s>1.55 else 1)" || break; done
done; (cd $O && sha256sum certs/*.json > certs_sha256.txt); echo ALLDONE
