#!/bin/bash
# VERIFY: full re-run of W3 with a freshly built binary (byte-identical to scratch/cert_a_w3), own checkpoint and output
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/W
ulimit -v 4000000
taskset -c 2,3 nice -n 10 scratch/verify/target/release/cert_a run alo=10.744520942758754 ahi=10.79296875 near=10.744140625,0.4,1,0.04 nolocal=1 sball=1/128 asplit=6 azr=0.03 athr=1e-5 threads=1 maxboxes=8e6 ckpt=scratch/verify/w3v.ckpt sample=3000 out=scratch/verify/w3v.json > scratch/verify/w3v.line 2>> scratch/verify/w3v.err
echo done > scratch/verify/w3v.done
