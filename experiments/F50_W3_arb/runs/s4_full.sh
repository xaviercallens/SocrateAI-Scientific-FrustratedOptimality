#!/bin/bash
# F50 S4-S7: all 554 492 leaves of the S1 dump, two processes (one per half), resumable by chunk. maxdepth = 10.
cd "$(dirname "$0")/.."
ulimit -v 4000000
nice -n 10 python3 -I f50_check.py scratch/leaves_w3.bin runs/check_a.jsonl 0 278000 maxdepth=10 > scratch/check_a.out 2>&1 &
nice -n 10 python3 -I f50_check.py scratch/leaves_w3.bin runs/check_b.jsonl 278000 554492 maxdepth=10 > scratch/check_b.out 2>&1 &
wait
echo done > runs/s4_full.done
