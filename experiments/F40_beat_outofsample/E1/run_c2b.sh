#!/bin/bash
# F40 addendum 1 (tag prereg/F40-a1): C2b, queued after the F42 chain (F42 then lean_certify) on the shared lock. One core.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
S=experiments/F42_smooth_torus/E1/start.txt; L=/mnt/data/xdev-cache/leech-olean/lean.lock; E=experiments/F40_beat_outofsample/E1
until grep -q "lean_certify rc=" $S; do sleep 120; done
echo "start $(date -Is)"
cd $E && flock $L taskset -c 2 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I f40_c2b.py run; echo "c2b rc=$? $(date -Is)"
echo ALLDONE
