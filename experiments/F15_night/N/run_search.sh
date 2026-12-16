#!/bin/bash
# F15-N it05: detached multistart driver. Resumable: re-run the same command; finished starts are skipped.
# Usage: bash run_search.sh "2 3 4 5" ; bash run_search.sh "6 7 8"
cd "$(dirname "$0")"
ulimit -v 4000000
for k in $1; do
  taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-jax-uv/bin/python search2.py $k 200 2026 scratch/runs3/k$k.jsonl
done
echo "DONE $1" >> scratch/runs3/done.txt
