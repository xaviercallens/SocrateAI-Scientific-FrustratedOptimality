#!/bin/bash
# L6c : balayage de 1e7 a 3e7 en 40 tranches ; usage : run_w5.sh CORE PARITY (0 ou 1). Reprise : une tranche finie est sautee.
# Attend la fin du recensement L7 (deux lignes dans census_done.txt). Le worker 0 fait d'abord les deux tranches de controle.
cd "$(dirname "$(readlink -f "$0")")"; B=../L4_high_h/rust/target/release/hiscan
while [ "$(grep -c done ../L7_second_sign_change/out/census_done.txt 2>/dev/null)" != "2" ]; do sleep 120; done
if [ "$2" = 0 ]; then
  [ -s out/ka_10000000_10500000_dt0.02.txt ] || { taskset -c "$1" nice -n 19 $B scan 10000000 10500000 0.02 | grep -v "^EVENT h=1[023] " > out/ka.part && mv out/ka.part out/ka_10000000_10500000_dt0.02.txt; }
  [ -s out/kb_9500000_10000000.txt ] || { taskset -c "$1" nice -n 19 $B scan 9500000 10000000 0.04 | grep -v "^EVENT h=1[023] " > out/kb.part && mv out/kb.part out/kb_9500000_10000000.txt; }
fi
for k in $(seq 0 39); do
  [ $((k % 2)) = "$2" ] || continue
  a=$((10000000 + 500000 * k)); b=$((a + 500000)); o=out/w5_${a}_${b}.txt
  grep -q "^END h=46" "$o" 2>/dev/null && continue
  taskset -c "$1" nice -n 19 $B scan $a $b 0.04 | grep -v "^EVENT h=1[023] " > "$o.part" && mv "$o.part" "$o"
done
echo "worker $2 done" >> out/w5_done.txt
