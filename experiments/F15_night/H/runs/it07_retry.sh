#!/bin/bash
# after the leaf checks: retry every leaf not re-certified at depth 10 with a refinement cap of 20
cd "$(dirname "$0")/.."
ulimit -v 4000000
P=/mnt/data/xdev-cache/venv-arb/bin/python
while [ ! -f runs/it03_check.done ]; do sleep 60; done
for iv in "10.79296875 11.79296875" "11.79296875 13.79296875" "13.79296875 16" "16 16.25" "16.25 17.25" "17.25 19.25" "19.25 23.25" "23.25 24"; do
  set -- $iv
  taskset -c 2,3 nice -n 10 $P -I retry_failed.py scratch/leaves_$1_$2.bin $1 $2 runs/check_$1_$2.jsonl runs/retry_$1_$2.jsonl 20 >> scratch/retry.out 2>&1
done
echo done > runs/it07_retry.done
