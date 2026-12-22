#!/bin/bash
# F45 stage X (prereg/F45). Scans from t=0.5 (zetascan start) to tmax, so C2 (F22c zeros t<=200) uses the same run. Sequential, cores 4,5.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
Z=rust/zetascan/target/release/zetascan; O=experiments/F45_alignement_cscl_zns/X/scans; mkdir -p $O
run() { f=$O/$1.txt; [ -s $f ] && grep -q "^done" $f && return; { echo "== $*"; taskset -c 4,5 nice -n 19 $Z $1 100000 scan $2 $3 0.025 $4 0.02; echo done; } > $f 2>&1; }
run nacl 1.55 2.30 146
run cscl 1.55 2.31 500
run zns 1.55 2.20 360
echo ALLDONE
