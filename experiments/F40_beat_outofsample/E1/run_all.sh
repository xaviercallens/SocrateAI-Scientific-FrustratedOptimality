#!/bin/bash
# F40 round 1, one core, background, resumable. Tag prereg/F40. Queues behind F39 through the shared lock.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F40_beat_outofsample/E1
PY=/mnt/data/xdev-cache/venv-arb/bin/python3
taskset -c 2 nice -n 19 $PY -I f40.py run; echo "run rc=$?"
taskset -c 2 nice -n 19 $PY -I f40.py planted; echo "planted rc=$?"
echo ALLDONE
