# F16-P LOG: sharpening the certified Phi_3 lower bound toward 6.845e-4

Producer, 2026-12-16. Compute: `taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`, **nproc=1** throughout (two other
tracks share cores 2,3 tonight; single-threaded processes only, per this run's rules). Python: Arb runs use
`/mnt/data/xdev-cache/venv-arb/bin/python -I`.

Baseline (F8-A2 GLOBAL CERTIFICATE): Phi_3 > 3e-4 [Tier B], complete cover, 1 950 815 boxes, 4613s on 2 cores.
Known local fact (F8-A2, runs/fix_local_6.84e-4_out.json in F8_decisive/A2_phi3): on the box
p in [1.18367.., 1.23054..] x [1.18367.., 1.23054..] x [0.47656.., 0.52344..] x [0.47656.., 0.52344..] x
[-0.23054.., -0.18367..] (half-width 0.0234375 around the reduced mcc Gram), F_S(G) = max(log theta_G(beta),
log theta_{G^-1}(beta)) - log theta_FCC(beta) >= 6.84e-4 at beta = 1.327152, COMPLETE, 46 371 boxes, 0 failed.
Tier X reference: the frustopt numerical minimiser gives F_S(mcc) = 6.8454e-4.

## Plan (this track)
Route chosen: instead of writing a new Rust certifier from scratch (PREREG route P1), reuse the existing Arb
certifier (F8-A2 cert2.py, copied here unmodified as cert3.py) and add ONE shortcut: a box of the global
branch-and-bound that is fully inside the box above is closed immediately, citing that already-complete local
certificate, instead of re-running the lemma. This is sound (a sub-box of an already-proved box inherits the
bound) and is gated by an assertion: the shortcut only fires if the global target t does not exceed the local
certificate's own t (6.84e-4). The hypothesis is that most of the depth (hence most of the 1.95M boxes) in the
original 3e-4 run was spent resolving the shrinking margin near mcc itself; skipping that region with a result
already in hand should let the global sweep reach a much higher t than 3e-4 in comparable or less time.

## it01 (setup + code change + smoke tests)
- Copied F8_decisive/A2_phi3/cert2.py byte-for-byte to P/cert3.py (sha256 df5d4de...716cb0a, matches the
  committed F8 file). Added: (a) in `process()`, an early return `('closed', None, -2.0)` when the box is a
  subset of `CFG['exclude_lo']..exclude_hi`, guarded by `assert t_exact_val <= exclude_t + 1e-18`; (b) in
  `setup()`, `CFG['t_exact_val']`; (c) in `main()`, a separate `excluded` counter and an `(excl N)` field in the
  per-level log line. No other line changed (diff is additive only).
- Smoke test 1 (root box == exclude box, t=6.84e-4): closes in 1 box, 0.1s, `excl 1`. Correct.
- Smoke test 2 (same box, t=7e-4 > exclude_t): raises AssertionError and the run crashes (no silent false
  close). Correct: the guard works.
- Smoke test 3 (root box = exclude box stretched by 2^-20 on coordinate 0, t=6.84e-4, maxboxes=2000): the
  sub-boxes that stay inside the excluded box close instantly via the shortcut (16, then 204 at level 11); the
  thin sliver that sticks out needs normal deep bisection (still open at the box cap, as expected: it is a
  sliver of a region whose boundary sits right where the true margin shrinks). No box outside the excluded
  region was ever closed via the shortcut. Correct: the subset test does not over-fire.
- Files: runs/smoke_test*.json, runs/smoke_test*_out.json (small, kept; not the real run).

## it02 (launch of the real global run)
- Config runs/global_excl_6.84e-4.json: same root box, R, cut, minkowski3, use_order, poisson1d defaults as the
  accepted F8 GLOBAL CERTIFICATE run (runs/h5_global_t3e-4_exact.json in F8_decisive/A2_phi3), t=0.000684
  (matches the local certificate's own float exactly, not a rounded-up value), nproc=1 (compute rule),
  checkpoint in scratch/ckpt/ (per-level, resumable), maxboxes=2e7, split="width".
- Launched detached (setsid nohup, stdout/stderr to runs/global_excl_6.84e-4.log), cores 2,3, nice 10,
  ulimit -v 4000000. PID logged below as it progresses.

## it03 (status at the point this session stops watching)
- Still running, healthy, single core (taskset -c 2,3, one worker thread at a time, ~90-94% CPU on one of the
  two allowed cores, nice 10, under the 4GB virtual-memory cap). PID 3348471 (coordinator) / 3348475 (worker,
  forkserver child). Checkpoint: scratch/ckpt/global_excl_6.84e-4.ckpt.json, written after every level, so the
  run can be resumed (or safely killed and restarted) by a later session without losing work.
- Progress log (runs/global_excl_6.84e-4.log), last line at the time of writing:

  level 24: eval 115264 closed 6831 (excl 0) infeasible 11539 split 96894  total 431923  open_vol 5.775e-03  2309s

- Reading: after 2309s (38.5 min) of single-core compute, 5.8e-3 of the root volume is still open, and the
  `excl` counter is still 0 (no box has yet become small enough, on all 5 Gram parameters, to fall entirely
  inside the excluded mcc box, whose own half-widths are 0.0234 — a box only gets that small after roughly
  level 28-30 given the splitting rule used here, by a rough normalised-width count). So this run has NOT yet
  reached the part of the domain where the new shortcut was expected to help; up to level 24 it is behaving
  like a plain (slower, single-core) repeat of the F8 GLOBAL CERTIFICATE run, which itself needed until level 35
  and 4613s (two cores) to close at the easier target t=3e-4. Reaching t=6.84e-4 needs more depth than that,
  both near mcc (where the shortcut should help once it starts firing) and near FCC/BCC (own margin only
  9.199e-4 - 6.84e-4 = 2.36e-4 there, thinner than at t=3e-4), so a full close could plausibly take several more
  hours of single-core time even with the shortcut.
- Decision (compute/time budget of this session, not a kill): stop watching here rather than block this report
  on a multi-hour run. The process is left running, detached, checkpointed; it does no harm to the other two
  tracks sharing the cores (single process, nice 10, one core at a time). A later session can check
  runs/global_excl_6.84e-4.log / scratch/ckpt/global_excl_6.84e-4.ckpt.json and either let it keep going, or
  kill it and restart with the checkpoint, or try the Rust port (PREREG route P1) instead, which should be much
  faster once (if) it is written and tested — not attempted here for lack of time.
- No kill triggered: no box anywhere in the run has returned a margin below the claimed bound; the `excl`
  shortcut has not mis-fired (checked by the smoke tests in it01); no Arb failures (0 in `stats['failed']`
  throughout).

## Metric at the end of this session
Certified lower bound reached and CLOSED (complete=True, usable as a citable statement): **3e-4**, unchanged
from F8-A2's GLOBAL CERTIFICATE (not improved in this session: the new run that targets 6.84e-4 is still open,
see it03). No new Tier B/[B*] statement is added to the repository by this track; the shortcut technique and the
run in progress are reported as a lead, not a result.
