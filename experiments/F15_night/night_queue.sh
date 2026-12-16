#!/bin/bash
# F15 night queue: ONE compute job at a time (resource protection after two session crashes, 2026-12-15).
# Every step is resumable (checkpoint / done-marker / skip-finished), so this script can be re-run after a crash.
# Progress: night_queue.log. Stop: kill the PID in night_queue.pid (then its current child).
cd "$(dirname "$0")"
F=$PWD
echo $$ > night_queue.pid
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 XLA_FLAGS=--xla_cpu_multi_thread_eigen=false
log() { echo "$(date '+%F %T') $*" >> $F/night_queue.log; }
step() {  # step <name> <dir> <command...>   (nice 19 + idle I/O on top of the scripts' own taskset/nice)
  local name=$1 dir=$2; shift 2
  if [ -f $F/.q_$name.done ]; then log "skip $name (done)"; return; fi
  log "start $name"
  (cd $dir && ionice -c3 nice -n 19 "$@")
  local rc=$?
  log "end $name rc=$rc"
  [ $rc -eq 0 ] && touch $F/.q_$name.done
}

# 0. let the three short non-resumable jobs of the previous session finish (L verify rebuild, D5 search, W probe)
for p in 3273965 3298653 3299852; do while kill -0 $p 2>/dev/null; do sleep 60; done; done
log "short jobs finished"

# 1. W: fallback run 1 on [10.759765625, 10.79296875] (resumes from scratch/fb1.ckpt)
step W_fb1 W bash runs/fb1.sh

# 2. N: decorated k=3, then multistart k = 3..8 (finished starts are skipped)
step N_dec3 N bash -c 'ulimit -v 4000000; taskset -c 2,3 /mnt/data/xdev-cache/venv-jax-uv/bin/python it08_decorated.py 3 scratch/dec/k3.jsonl'
for k in 3 4 5 6 7 8; do step N_search$k N bash run_search.sh "$k"; done

# 3. H: remaining T1 re-runs with leaf dump, then Arb re-certification of every run, then the far-zone audit
step H_rerun H bash runs/it02_rerun.sh
step H_check H bash runs/it03_check.sh
step H_far   H bash runs/it05_far_audit.sh

log "QUEUE DONE"
