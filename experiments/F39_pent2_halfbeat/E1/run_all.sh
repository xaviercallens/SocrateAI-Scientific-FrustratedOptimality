#!/bin/bash
# F39, one core, background, resumable. Tag prereg/F39. Queues behind the F37 extension through the shared lock.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F39_pent2_halfbeat/E1
PY=/mnt/data/xdev-cache/venv-arb/bin/python3
taskset -c 2 nice -n 19 $PY -I f39.py run; echo "run rc=$?"
taskset -c 2 nice -n 19 $PY -I f39.py planted; echo "planted rc=$?"
echo ALLDONE
