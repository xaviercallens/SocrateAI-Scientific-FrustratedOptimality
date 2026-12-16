#!/bin/bash
# W3: full run on A = [alo, 10.79296875], alo = 11813725711446/2^40 < a_c, with the H4 near zone (a0 = 10.744140625,
# it01) and the S-ball basins (Lemma W2s, sigma0 = 1/128, it06) at the 7 BCC/FCC chart points. Detached, checkpointed.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/W
ulimit -v 4000000
taskset -c 2,3 nice -n 10 scratch/cert_a_w3 run alo=10.744520942758754 ahi=10.79296875 near=10.744140625,0.4,1,0.04 nolocal=1 sball=1/128 asplit=6 azr=0.03 athr=1e-5 threads=1 maxboxes=8e6 ckpt=scratch/w3.ckpt sample=3000 out=runs/w3.json > runs/w3.line 2>> runs/w3.err
echo done > runs/w3.done
