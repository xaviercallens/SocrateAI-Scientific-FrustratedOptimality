#!/bin/bash
# F13-T1 it08: resumable sweep (skips intervals already certified in sweep_log.jsonl)
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F13_conjectures/T1
B=scratch/target2/release/cert_a
taskset -c 2,3 nice -n 10 $B sweep a0=16 a1=24 w=2 wmax=4 near=10.79296875,0.4,1,0.04 nolocal=1 maxboxes=1.2e6 threads=2 log=runs/sweep_log.jsonl >> runs/sweep_hi3.out 2>&1
taskset -c 2,3 nice -n 10 $B sweep a0=10.79296875 a1=16 w=1 wmax=4 near=10.79296875,0.4,1,0.04 nolocal=1 maxboxes=1.2e6 threads=2 log=runs/sweep_log.jsonl >> runs/sweep_lo3.out 2>&1
echo DONE > runs/sweep.done
