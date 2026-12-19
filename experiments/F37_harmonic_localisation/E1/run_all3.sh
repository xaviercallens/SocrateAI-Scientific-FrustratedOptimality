#!/bin/bash
# F37 extension, one core, background, resumable (re-run the same command to resume). Tag prereg/F37e.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F37_harmonic_localisation/E1
taskset -c 2 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I f37c.py run; echo "run rc=$?"; echo ALLDONE
