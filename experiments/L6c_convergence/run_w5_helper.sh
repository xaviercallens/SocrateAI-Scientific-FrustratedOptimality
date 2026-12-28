#!/bin/bash
# L6c, ajout du 29 dec. 2026 (aucun changement de calcul) : quand le worker 1 a fini, prend les tranches paires restantes
# du worker 0 en partant du haut, sur le coeur donne, et s'arrete a la premiere tranche finie ou commencee par le worker 0.
# Meme commande que run_w5.sh ; le worker 0 saute une tranche finie (ligne END h=46). Usage : run_w5_helper.sh CORE
cd "$(dirname "$(readlink -f "$0")")"; B=../L4_high_h/rust/target/release/hiscan
while ! grep -q "worker 1 done" out/w5_done.txt 2>/dev/null; do sleep 120; done
for k in $(seq 38 -2 0); do
  a=$((10000000 + 500000 * k)); b=$((a + 500000)); o=out/w5_${a}_${b}.txt
  grep -q "^END h=46" "$o" 2>/dev/null && break
  [ -e "$o.part" ] && break
  taskset -c "$1" nice -n 19 $B scan $a $b 0.04 | grep -v "^EVENT h=1[023] " > "$o.helper.part" && mv "$o.helper.part" "$o"
done
echo "helper done" >> out/w5_done.txt
