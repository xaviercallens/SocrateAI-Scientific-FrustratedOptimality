#!/bin/bash
# H2 for the F12-H4 far zone (a0 = 24): re-run far.rs (verbatim copy) with EVERY leaf written (sample every 1)
cd "$(dirname "$0")/.."
ulimit -v 4000000
[ -f runs/far_a24_rerun.txt ] || { taskset -c 2,3 nice -n 10 scratch/far 24 3 4 8.27e-8 3e7 scratch/far_a24_all.bin 1 > runs/far_a24_rerun.tmp 2>&1 && mv runs/far_a24_rerun.tmp runs/far_a24_rerun.txt; }
echo done > runs/it04_far.done
