#!/bin/bash
# H2: for each of the eight F13-T1 runs (in the order of it02_rerun.sh), once its re-run line exists:
# exact tiling check of the dumped leaves, then the Arb / exact re-certification of every leaf (resumable by chunk).
cd "$(dirname "$0")/.."
ulimit -v 4000000
P=/mnt/data/xdev-cache/venv-arb/bin/python
for iv in "10.79296875 11.79296875" "11.79296875 13.79296875" "13.79296875 16" "16 16.25" "16.25 17.25" "17.25 19.25" "19.25 23.25" "23.25 24"; do
  set -- $iv
  t=runs/rerun_$1_$2
  while [ ! -f $t.line ]; do sleep 60; done
  [ -f runs/tiling_$1_$2.txt ] || taskset -c 2,3 nice -n 10 $P -I tiling.py scratch/leaves_$1_$2.bin $t.line > runs/tiling_$1_$2.txt 2>&1
  taskset -c 2,3 nice -n 10 $P -I check_leaves.py scratch/leaves_$1_$2.bin $1 $2 runs/check_$1_$2.jsonl maxdepth=10 >> scratch/check_$1_$2.out 2>&1
done
echo done > runs/it03_check.done
