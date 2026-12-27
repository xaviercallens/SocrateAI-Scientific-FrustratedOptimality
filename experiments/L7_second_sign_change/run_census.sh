#!/bin/bash
# L7 : recensement de 20 000 a 1 000 000 en tranches de 49 000 ; usage : run_census.sh CORE PARITY. Attend la fin du balayage de nuit de L4.
cd "$(dirname "$0")"; B=rust/target/release/census; N=../L4_high_h/out/night_done.txt
while [ "$(grep -c done $N 2>/dev/null)" != 2 ]; do sleep 60; done
for k in $(seq 0 19); do
  [ $((k % 2)) = "$2" ] || continue
  a=$((20000 + 49000 * k)); b=$((a + 49000)); o=out/census_${a}_${b}.txt
  [ -f "$o" ] && continue
  taskset -c "$1" nice -n 19 $B scan 9 $a $b 0.02 11.42 11.4454 11.50 11.55 11.60 11.65 11.70 | awk '/^ZERO/ {k=sprintf("%.6f %.4f",$2,$3); if (!(k in s)) {s[k]=1; print}; next} {print}' > "$o.part" && mv "$o.part" "$o"
done
echo "worker $2 done" >> out/census_done.txt
