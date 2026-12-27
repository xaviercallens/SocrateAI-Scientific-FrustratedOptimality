#!/bin/bash
# L6 : calcul principal, puis K1, puis K3 ; un seul coeur ; sorties dans out/.
cd "$(dirname "$0")"; PY=${PY:-python3}; C=${1:-3}
taskset -c $C nice -n 19 $PY -I l6.py main out/main.json 2> out/main.log
taskset -c $C nice -n 19 $PY -I l6.py k1 > out/k1.txt 2> out/k1.err; echo "k1 exit $?" >> out/k1.txt
taskset -c $C nice -n 19 $PY -I l6.py k3 out/k3.json 2> out/k3.log
echo done > out/run_done.txt
