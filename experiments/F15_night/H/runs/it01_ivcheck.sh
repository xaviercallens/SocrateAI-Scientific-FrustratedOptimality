#!/bin/bash
# H1: 3 seeds x 100000 rounds of every operation of interval.rs, checked in exact rationals / Arb
cd "$(dirname "$0")/.."
ulimit -v 4000000
B=scratch/target/release/ivdump; P=/mnt/data/xdev-cache/venv-arb/bin/python
for s in 11 12 13; do
  taskset -c 2,3 nice -n 10 $B 100000 $s | taskset -c 2,3 nice -n 10 $P -I ivcheck.py > runs/it01_ivcheck_seed$s.txt
done
echo done > runs/it01_ivcheck.done
