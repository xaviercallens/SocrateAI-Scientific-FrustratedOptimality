#!/bin/bash
# F44 W4 (PREREG prereg/F44): zetascan, window 1.55<=sigma<=2.30, 0.5<=t<=146, grid 0.025 x 0.02, N=100000. Sequential, cores 4,5.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
Z=rust/zetascan/target/release/zetascan; O=experiments/F44_temoins/E4/scans; mkdir -p $O
for k in nacl naclscr:1 naclscr:2 naclscr:3 naclscr:4 naclscr:5 naclscrk:1 naclscrk:2 naclscrk:3 naclscrk:4 naclscrk:5; do
  f=$O/$(echo $k | tr ':' '_').txt; [ -s $f ] && grep -q "^done" $f && continue
  { echo "== $k"; taskset -c 4,5 nice -n 19 $Z $k 100000 scan 1.55 2.30 0.025 146 0.02; echo "done"; } > $f 2>&1
done
echo ALLDONE
