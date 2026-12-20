#!/bin/bash
# Queue (one heavy job at a time): wait for F40 to release the shared lock, run F42, then the full Lean certification.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
L=/mnt/data/xdev-cache/leech-olean/lean.lock; E=experiments/F42_smooth_torus/E1
date -Is > $E/start.txt
flock $L bash $E/run.sh > $E/run_output.txt 2>&1; echo "F42 rc=$? $(date -Is)" >> $E/start.txt
OUTDIR=/mnt/data/xdev-cache/lean_certify_F42chain flock $L bash repro/lean_certify.sh > $E/lean_certify_output.txt 2>&1; echo "lean_certify rc=$? $(date -Is)" >> $E/start.txt
