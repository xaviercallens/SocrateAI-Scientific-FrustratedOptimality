#!/bin/bash
# sequential, one job at a time; tag prereg/F33
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
T=rust/frustopt/target/release/torus; C=experiments/F33_torus_cert/E1; PY=/mnt/data/xdev-cache/venv-arb/bin/python3
run() { mat=$1; M=$2; N=$3; cap=$4; s1=$5; s2=$6; mid=$7
  taskset -c 2,3 nice -n 19 $T $mat $M $N $mid $mid 0.1 $cap 0.05 $C/certs
  f=$C/certs/cert_${mat}_${mid}0.json; [ -f $f ] || f=$C/certs/cert_${mat}_${mid}.json
  [ -f $f ] && taskset -c 2,3 nice -n 19 $PY -I $C/check_cert.py $mat $f $s1 $s2; echo "rc=$?"; }
for i in "2.24 2.25 2.245" "2.25 2.26 2.255" "2.26 2.27 2.265" "2.27 2.28 2.275" "2.28 2.29 2.285"; do run nacl 30 4000 2000000 $i; done
f=$C/certs/cert_nacl_2.245.json; [ -f $f ] || f=$C/certs/cert_nacl_2.245*.json
echo "--- controls"; taskset -c 2,3 nice -n 19 $PY -I $C/check_cert.py nacl $f 2.24 2.25 --plant; echo "rc=$?"
taskset -c 2,3 nice -n 19 $PY -I $C/check_cert.py nacl $f 2.24 2.25 drop_leaf; echo "rc=$?"
for i in "2.48 2.49 2.485" "2.49 2.50 2.495" "2.50 2.51 2.505" "2.51 2.52 2.515" "2.52 2.53 2.525"; do run col 40 20000 4000000 $i; done
echo ALLDONE
