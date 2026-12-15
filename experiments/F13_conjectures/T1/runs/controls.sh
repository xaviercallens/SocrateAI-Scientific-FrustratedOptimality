#!/bin/bash
# F13-T1 it09-it11: re-runs with closed-box samples (for the Arb audit), negative control, planted fault
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F13_conjectures/T1
B="taskset -c 2,3 nice -n 10 scratch/target2/release/cert_a run"
N="near=10.79296875,0.4,1,0.04 nolocal=1 threads=2"
$B alo=10.79296875 ahi=11.79296875 $N maxboxes=1.2e6 sample=3000 out=runs/it09_lo.json > runs/it09_lo.line 2> runs/it09_lo.txt
$B alo=19.25 ahi=23.25 $N maxboxes=1.2e6 sample=1000 out=runs/it09_hi.json > runs/it09_hi.line 2> runs/it09_hi.txt
# negative control: a_c - 0.05 <= 10.6953125 < 10.734375 <= a_c - 0.01 ; no near certificate is valid below 10.79296875
$B alo=10.6953125 ahi=10.734375 nolocal=1 threads=2 maxboxes=6e5 out=runs/it10_neg.json > runs/it10_neg.line 2> runs/it10_neg.txt
# planted fault: claim Phi_a >= Phi*(a) + 1 (false) on [16, 16.25]
$B alo=16 ahi=16.25 $N shift=1.0 maxboxes=6e5 out=runs/it11_planted.json > runs/it11_planted.line 2> runs/it11_planted.txt
echo DONE > runs/controls.done
