#!/bin/bash
# F48 stage X (prereg/F48). Waits for any running torus_g, then target 2.15 and an upward ladder (0.01) until CERT_NO_ZERO.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
while pgrep -x torus_g > /dev/null; do sleep 60; done
T=rust/frustopt/target/release/torus_g; O=experiments/F48_wurtzite/X; mkdir -p $O/certs
s=2.15
while :; do
  line=$(taskset -c 4,5 nice -n 19 $T wurtzite 13 20000 $s $s 0.1 20000000 0.0 $O/certs smooth o2); echo "$line" | tee -a $O/search.txt
  echo "$line" | grep -q CERT_NO_ZERO && break
  s=$(python3 -c "print(f'{$s+0.01:.2f}')"); python3 -c "import sys; sys.exit(0 if $s<2.20 else 1)" || break
done
(cd $O && sha256sum certs/*.json > certs_sha256.txt 2>/dev/null); echo ALLDONE
