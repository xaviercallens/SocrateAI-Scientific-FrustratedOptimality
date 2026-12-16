#!/bin/bash
# VERIFY P2 (dyadic a-ends; the first attempt with 10.7/10.72 stopped at the "am must be exact" assertion) and an Arb
# audit of the re-run's closed sample with a different seed
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/W
ulimit -v 4000000
B=scratch/verify/target/release/cert_a
P="probe=1.190550789,1.190550789,0.396850263,0.396850263,-0.396850263,0.008"
O=scratch/verify
taskset -c 2,3 nice -n 10 $B run alo=10.6953125 ahi=10.71875 near=10.6953125,0.4,1,0.04 nolocal=1 threads=1 maxboxes=300000 sball=1/128 asplit=6 azr=0.03 athr=1e-5 $P out=$O/p2.json > $O/p2.line 2> $O/p2.err
cd audit && taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I audit_t1.py ../$O/w3v.json 3000 2 0 5 > ../$O/audit_w3v_seed5.txt 2>&1
cd .. && echo done > $O/planted2.done
