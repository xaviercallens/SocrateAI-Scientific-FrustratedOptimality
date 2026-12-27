#!/bin/bash
# L4, addendum 1 : balayage de 1e6 a 1e7 en 18 tranches ; usage : run_night.sh CORE PARITY (0 ou 1). Reprise : une tranche finie est sautee.
cd "$(dirname "$0")"; B=rust/target/release/hiscan
for k in $(seq 0 17); do
  [ $((k % 2)) = "$2" ] || continue
  a=$((1000000 + 500000 * k)); b=$((a + 500000)); o=out/night_${a}_${b}.txt
  grep -q "^END h=46" "$o" 2>/dev/null && continue
  taskset -c "$1" nice -n 19 $B scan $a $b 0.04 | grep -v "^EVENT h=1[023] " > "$o.part" && mv "$o.part" "$o"
done
echo "worker $2 done" >> out/night_done.txt
