#!/bin/bash
# H2 for the F12-H4 far zone: tiling check, Arb audit of every leaf (resumable), inf-sup re-audit of ball failures
cd "$(dirname "$0")/.."
ulimit -v 4000000
P=/mnt/data/xdev-cache/venv-arb/bin/python
# wait for the far re-run and for the end of the eight T1 re-runs (keep at most two of my processes on cores 2,3)
while [ ! -f runs/far_a24_rerun.txt ] || [ ! -f runs/it02_rerun.done ]; do sleep 60; done
[ -f runs/tiling_far_a24.txt ] || taskset -c 2,3 nice -n 10 $P -I tiling.py scratch/far_a24_all.bin far 1.0,1.0,0.0,0.0,-0.75 1.5,2.234375,0.5,0.5,0.75 > runs/tiling_far_a24.txt 2>&1
taskset -c 2,3 nice -n 10 $P -I far/audit_far_all.py scratch/far_a24_all.bin 24 3 4 runs/far_a24_audit.jsonl > scratch/far_audit.out 2>&1
$P -I far/bad2txt.py scratch/far_a24_all.bin runs/far_a24_audit.jsonl scratch/far_bad.txt > runs/far_a24_bad.txt
taskset -c 2,3 nice -n 10 $P -I far/audit_far_infsup.py scratch/far_bad.txt > runs/far_a24_infsup.txt 2>&1
echo done > runs/it05_far_audit.done
