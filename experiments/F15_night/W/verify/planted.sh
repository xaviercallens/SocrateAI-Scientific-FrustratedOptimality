#!/bin/bash
# VERIFY planted faults / negative controls on the BCC probe cell (as it07: radius 0.008 around the BCC chart point)
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F15_night/W
ulimit -v 4000000
B=scratch/verify/target/release/cert_a
P="probe=1.190550789,1.190550789,0.396850263,0.396850263,-0.396850263,0.008"
C="near=10.744140625,0.4,1,0.04 nolocal=1 threads=1 maxboxes=300000"
O=scratch/verify
# P0 control: same as it07 (should close)
taskset -c 2,3 nice -n 10 $B run alo=10.744520942758754 ahi=10.79296875 $C sball=1/128 asplit=6 azr=0.03 athr=1e-5 $P out=$O/p0.json > $O/p0.line 2> $O/p0.err
# P1: no S-ball leaves (uniform B&B on the window): must not close
taskset -c 2,3 nice -n 10 $B run alo=10.744520942758754 ahi=10.79296875 $C $P out=$O/p1.json > $O/p1.line 2> $O/p1.err
# P2: S-ball leaves kept, but A = [10.70, 10.72] < a_c (BCC beats mcc there): must not close
taskset -c 2,3 nice -n 10 $B run alo=10.7 ahi=10.72 near=10.69921875,0.4,1,0.04 nolocal=1 threads=1 maxboxes=300000 sball=1/128 asplit=6 azr=0.03 athr=1e-5 $P out=$O/p2.json > $O/p2.line 2> $O/p2.err
# P3: S-ball leaves, window A, but Phi* raised by 3e-4 (false claim near BCC for a close to a_c): must not close
taskset -c 2,3 nice -n 10 $B run alo=10.744520942758754 ahi=10.79296875 shift=3e-4 $C sball=1/128 asplit=6 azr=0.03 athr=1e-5 $P out=$O/p3.json > $O/p3.line 2> $O/p3.err
echo done > $O/planted.done
