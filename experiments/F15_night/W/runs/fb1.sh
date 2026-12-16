#!/bin/bash
# fallback run 1: T1 configuration on A = [10.759765625, 10.79296875] (detached, checkpointed, single thread)
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/W
ulimit -v 4000000
taskset -c 2,3 nice -n 10 scratch/cert_a_fb run alo=10.759765625 ahi=10.79296875 near=10.744140625,0.4,1,0.04 nolocal=1 threads=1 maxboxes=6e6 ckpt=scratch/fb1.ckpt sample=3000 out=runs/fb1.json > runs/fb1.line 2>> runs/fb1.err
echo done > runs/fb1.done
