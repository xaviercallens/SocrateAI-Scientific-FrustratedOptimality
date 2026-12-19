#!/bin/bash
# F37 pilot, one core, background. Tag prereg/F37p.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F37_harmonic_localisation/E1
PY=/mnt/data/xdev-cache/venv-arb/bin/python3
taskset -c 2 nice -n 19 $PY -I f37b.py run; echo "run rc=$?"
taskset -c 2 nice -n 19 $PY -I f37b.py planted; echo "planted rc=$?"
echo ALLDONE
