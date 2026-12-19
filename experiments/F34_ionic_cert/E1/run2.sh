#!/bin/bash
# F34 sequential, one job at a time; tag prereg/F34. Run from anywhere.
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
T=rust/frustopt/target/release/torus; C=experiments/F34_ionic_cert/E1; PY=/mnt/data/xdev-cache/venv-arb/bin/python3; mkdir -p $C/certs
run() { mat=$1; M=$2; N=$3; cap=$4; s1=$5; s2=$6; mid=$7; pad=$8
  taskset -c 2,3 nice -n 19 $T $mat $M $N $mid $mid 0.1 $cap $pad $C/certs
  f=$(ls $C/certs/cert_${mat}_${mid}*.json 2>/dev/null | head -1)
  if [ -n "$f" ]; then taskset -c 2,3 nice -n 19 $PY -I $C/check_cert.py $mat $f $s1 $s2; echo "rc=$?"; else echo "$mat [$s1,$s2] SEARCH UNDECIDED (no certificate)"; fi; }
for i in "2.31 2.32 2.315" "2.32 2.33 2.325" "2.33 2.34 2.335" "2.34 2.35 2.345" "2.35 2.36 2.355"; do run cscl 50 20000 20000000 $i 0.05; done
for i in "2.15 2.16 2.155" "2.16 2.17 2.165" "2.17 2.18 2.175" "2.18 2.19 2.185" "2.19 2.20 2.195" "2.20 2.21 2.205"; do run zns 50 20000 20000000 $i 0.05; done
f=$(ls $C/certs/cert_cscl_2.315*.json 2>/dev/null | head -1); [ -n "$f" ] && { echo "--- controls"; $PY -I $C/check_cert.py cscl $f 2.31 2.32 --plant; echo "rc=$?"; $PY -I $C/check_cert.py cscl $f 2.31 2.32 drop_leaf; echo "rc=$?"; }
echo ALLDONE2
