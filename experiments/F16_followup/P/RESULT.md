# F16-P RESULT: sharpening the certified Phi_3 lower bound (2026-12-16, producer report)

Producer report. **Not independently verified** (producer != verifier). Tiers: [B] Arb-certified, [B*] float64
outward-rounded intervals, [C] hand proof, [L] cited, [X] floating point. No novelty claim.

## 1. Statement

**No new certified statement.** The certified lower bound on Phi_3 reached and CLOSED by this session is the one
already on record: **Phi_3 > 3e-4 [Tier B]** (F8_decisive/A2_phi3/CERTIFICATE.md, GLOBAL CERTIFICATE, complete
cover, 1 950 815 boxes, 0 failed, verified accept_with_notes in VERIFY_global_math.md / VERIFY_global_code.md).
This session did not improve on it: the sharper attempt described below is still running and is NOT a proof
until it reports complete=True.

Known but unchanged facts used as context (all pre-existing, cited, not re-derived here):
- Local fact [Tier B]: on the box of half-width 0.0234375 around the reduced mcc Gram matrix,
  F_S(G) = max(log theta_G(beta), log theta_{G^-1}(beta)) - log theta_FCC(beta) >= 6.84e-4 at beta = 1.327152
  (F8_decisive/A2_phi3/runs/fix_local_6.84e-4_out.json: complete=True, 46 371 boxes, 0 failed).
- Tier X reference: the frustopt numerical minimiser gives F_S(mcc) = 6.8454e-4 (target of PREREG).

## 2. What was attempted (and is still running)

PREREG route P1 asked for a port to the F13-T1/F15-H Rust interval infrastructure, to go faster. Given the time
available in this session, a lower-risk, lower-effort route was tried instead: the existing Arb certifier
(F8-A2's cert2.py, Tier B, already verified in spirit by the accepted GLOBAL CERTIFICATE) was copied unchanged to
`cert3.py` and given one additive shortcut: a box of the global branch-and-bound that is a subset of the box
already proved above (local Tier B fact, t_local = 6.84e-4) is closed immediately, citing that file, instead of
re-running the per-box lemma. This is sound (a sub-box of an already-proved box inherits the bound) and is
gated by a hard assertion that the global target `t` never exceeds the cited local certificate's own `t`
(`AssertionError` otherwise, checked in a control, section 4). The hope was that most of the cost of going from
t=3e-4 to t=6.84e-4 is the ever-finer bisection needed near mcc itself (where the true infimum, 6.8454e-4
[Tier X], is approached), and that this could be skipped by reusing the box already certified there.

A global run was launched at t=0.000684 (matching the local certificate's float exactly), same root box and
domain reduction as the accepted GLOBAL CERTIFICATE run, **nproc=1** (this session's two cores are shared with
two other tracks tonight; single-threaded only), detached (setsid/nohup) with a per-level checkpoint
(`scratch/ckpt/global_excl_6.84e-4.ckpt.json`), log at `runs/global_excl_6.84e-4.log`.

At the point this session stopped watching (2309s = 38.5 min of single-core compute, level 24 of the
branch-and-bound):

    level 24: eval 115264 closed 6831 (excl 0) infeasible 11539 split 96894  total 431923  open_vol 5.775e-03  2309s

5.8e-3 of the root volume is still open, and the shortcut had not fired yet (`excl 0`): boxes only become small
enough, on all 5 Gram parameters, to fit inside the excluded mcc box after roughly level 28-30, by a rough
normalised-width count (the "width" splitting rule used here roughly halves one coordinate's width per step and
round-robins across the 5 parameters). Up to level 24 the run is simply a slower (single-core) repeat of the
accepted t=3e-4 run's own trajectory (which itself needed level 35 and 4613s on two cores to close). The process
was left running (checkpointed, detached); it may close on its own over several more hours, or may need the
Rust port after all if the FCC/BCC neighbourhood (own margin only 9.199e-4 - 6.84e-4 = 2.36e-4 at this target,
thinner than at t=3e-4) turns out to need deep bisection too, in which case the mcc-box shortcut alone would not
be enough and route P1 (Rust) would be the next thing to try.

## 3. Reproduction / how to continue

    cd experiments/F16_followup/P
    tail -f runs/global_excl_6.84e-4.log                      # check whether it has finished or is still going
    cat runs/global_excl_6.84e-4_out.json 2>/dev/null          # present only once the run reaches "RESULT"
    # to resume after a kill (checkpoint is per-level, exact dyadic bookkeeping):
    ulimit -v 4000000 && taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I cert3.py \
        runs/global_excl_6.84e-4.json runs/global_excl_6.84e-4_out.json

If/when it reports `complete=True` with `stats['failed']==0`, the metric is `cfg['t']` = 0.000684, i.e.
Phi_3 > 6.84e-4 [Tier B] (pending an independent verifier, as always in this repository); that would already be
within 0.0054e-4 of the Tier X target. If it looks like it will not close in reasonable time, the `excl` counter
in the log says whether the shortcut is even being used; if it climbs but `open_vol` still stalls, the remaining
difficulty is probably the FCC/BCC neighbourhood, not mcc, and a second, symmetric shortcut around FCC/BCC
(their own Tier X margin is 9.199e-4 - t, large enough that a similar small local Arb certificate there should be
cheap) is the next thing to try, mirroring F15-W's use of several chart boxes (BCC + 6 FCC reduced points) rather
than just the one around mcc.

## 4. Controls run on cert3.py (it01, smoke tests; see LOG.md)

1. Root box == the excluded box, t = 6.84e-4: closes in 1 box via the shortcut (0.1s). Correct.
2. Same box, t = 7e-4 (> the cited local certificate's own t): `AssertionError`, run aborts. The shortcut cannot
   silently certify more than what was actually proved locally.
3. Root box stretched slightly past the excluded box on one coordinate (dyadic offset 2^-20), t = 6.84e-4: the
   sub-boxes that end up fully inside the excluded box close instantly via the shortcut; the thin sliver that
   sticks out needs ordinary deep bisection and stays open at the box cap. No box outside the excluded region
   was ever closed by the shortcut (checked by inspecting which boxes contributed to the `excl` count at each
   level). Correct: the subset test does not over-fire.

No planted-fault control was run on the new code path beyond control 2 (the assertion test), for lack of time;
this is disclosed as a gap, not a pass.

## 5. What is NOT shown

- Phi_3 > 6.84e-4 is NOT certified by this session. Only Phi_3 > 3e-4 (pre-existing) stands.
- cert3.py's only change from the already-verified cert2.py is the additive shortcut described above and the
  bookkeeping counter; the rest of the file (all the actual Arb lemmas) is byte-identical to the committed,
  previously-verified cert2.py (checked by sha256 in LOG.md it01). The shortcut itself has not been reviewed by
  an independent verifier.
- PREREG route P1 (Rust interval infrastructure, reusing F13-T1/F15-H) was not attempted: writing and testing a
  new Rust certifier for a different comparator (max of two theta logs against a fixed FCC value, rather than a
  sum of two thetas against the mcc comparator over an a-interval) was judged too large and too error-prone to
  do safely in the time available without an independent verifier to check it; the lower-risk Arb-side shortcut
  was tried instead. It remains the natural next step if the current run does not close in reasonable time.
- PREREG route P2 (tightening DOMAIN.md) was not needed: nothing here suggests the domain lemmas, rather than
  the box count near mcc/FCC/BCC, are the bottleneck.
- No Lean formalisation. No independent audit of the in-progress run (it is not finished).

## 6. Kill status

**Not triggered.** No box, anywhere in the smoke tests or in the in-progress global run, has shown a margin
below the claimed threshold; the global domain's known controls (FCC/BCC margin 9.199e-4 at this beta, mcc
6.8454e-4 [Tier X]) are all consistent with Phi_3 >= 6.8454e-4 being the true value, not a violation of it.
