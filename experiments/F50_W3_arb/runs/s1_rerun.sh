#!/bin/bash
# F50 S1: re-run of W3 (options of F15_night/W/runs/w3.sh, no checkpoint, no sample) with the F15-H full leaf dump.
cd "$(dirname "$0")/.."
ulimit -v 4000000
F15H_DUMP=scratch/leaves_w3.bin nice -n 10 scratch/target/release/cert_a run alo=10.744520942758754 ahi=10.79296875 near=10.744140625,0.4,1,0.04 nolocal=1 sball=1/128 asplit=6 azr=0.03 athr=1e-5 threads=1 maxboxes=8e6 out=scratch/w3_rerun.json > runs/s1_rerun.tmp 2> scratch/s1_rerun.err && mv runs/s1_rerun.tmp runs/s1_rerun.line
echo done > runs/s1_rerun.done
