#!/bin/bash
# H2 prerequisite: re-run the eight F13-T1 a-interval certificates (same options, threads=1) with a FULL leaf dump.
# Resumable: an interval whose .line file exists is skipped.
cd "$(dirname "$0")/.."
ulimit -v 4000000
B=scratch/target/release/cert_a
for iv in "10.79296875 11.79296875" "11.79296875 13.79296875" "13.79296875 16" "16 16.25" "16.25 17.25" "17.25 19.25" "19.25 23.25" "23.25 24"; do
  set -- $iv
  t=runs/rerun_$1_$2
  [ -f $t.line ] && continue
  F15H_DUMP=scratch/leaves_$1_$2.bin taskset -c 2,3 nice -n 10 $B run alo=$1 ahi=$2 near=10.79296875,0.4,1,0.04 nolocal=1 maxboxes=1.2e6 threads=1 > $t.tmp 2> scratch/rerun_$1_$2.err && mv $t.tmp $t.line
done
echo done > runs/it02_rerun.done
