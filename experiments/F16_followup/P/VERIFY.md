# F16-P VERIFY: independent adversarial verification of the producer's report

Verifier: independent session, 2026-12-16. Producer files (`cert3.py`, `runs/*`, `scratch/*`, `LOG.md`, `RESULT.md`)
were **not modified**. All checks below were re-run independently, mostly with my own code/configs, in
`/tmp/verify_faultP/` (scratch, outside the repo) and with new output files under `/tmp/` (never overwriting the
producer's `runs/*_out.json`). Compute rules followed: `ulimit -v 4000000`, `taskset -c 2,3 nice -n 10`,
single-threaded.

## 1. Claim-by-claim check

**Claim: "No new certified statement; Phi_3 > 3e-4 is the unchanged baseline."**
Confirmed. `F8_decisive/A2_phi3/runs/h5_global_t3e-4_exact_out.json` has `coverage_exact: True`,
`stats = {closed: 546059, infeasible: 429349, evaluated: 1950815, failed: 0}`, matching CERTIFICATE.md's
GLOBAL CERTIFICATE row exactly. This is pre-existing (dated 2026-12-15), not touched this session.

**Claim: cert3.py = cert2.py byte-identical + one additive shortcut.**
Confirmed two ways:
- `sha256sum F8_decisive/A2_phi3/cert2.py` = `df5d4de4918ca93db281423101c39be0abda9784e38268d87a6be15be716cb0a`,
  matching the hash the producer cites and the hash stored in the GLOBAL CERTIFICATE's own output JSON.
- `diff F8_decisive/A2_phi3/cert2.py F16_followup/P/cert3.py`: every changed line is either (a) setting
  `CFG['t_exact_val']` (new bookkeeping variable, not used by any pre-existing logic), (b) the 8-line shortcut
  block in `process()`, or (c) the `excl`/`c_ex` counters and the extended log line. No pre-existing line was
  altered. This matches the producer's claim exactly.

**Claim: the shortcut is sound (sub-box of an already-proved box inherits the bound).**
Agreed on inspection: the code checks, for a box `(lo,hi)`, that it is a numeric subset of `(exclude_lo,
exclude_hi)` (`lo[j] >= excl[j] and hi[j] <= exhi[j]` for all 5 coordinates) AND that the global target
`t <= exclude_t` (the local certificate's own proved threshold), raising `AssertionError` otherwise. Box
coordinates here are exact dyadic Python floats (every split takes an exact midpoint of a dyadic interval, per the
checkpoint comment "boxes are dyadic, so JSON floats are exact"), so the float comparisons are exact, not an
interval-rounding risk. If F_S(G) >= t_local holds for every G in the big box (which is what "closed, complete,
0 failed" means for the cited local run), it holds for every G in any sub-box, and a fortiori for any t <= t_local.
Logic is sound.

**Claim: the real run's `exclude_lo/exclude_hi/exclude_t` match the actual cited local certificate file.**
Confirmed by direct comparison: `runs/global_excl_6.84e-4.json`'s `exclude_lo`/`exclude_hi`/`exclude_t` are
byte-for-byte equal to `F8_decisive/A2_phi3/runs/fix_local_6.84e-4.json`'s `root_lo`/`root_hi`/`t`, and that file's
own output (`fix_local_6.84e-4_out.json`) shows `coverage_exact: True`, `stats = {closed: 23186, infeasible: 0,
evaluated: 46371, failed: 0}` — i.e. "46 371 boxes, 0 failed" is exactly right, and the box really was proved
complete under cert2.py (the same, independently-reviewed algorithm: `VERIFY_cert2.md` section 0 lists
`h2e_l_6.84e-4.json`, the predecessor config for the same box/target, as in its reviewed scope).

**Claim: three smoke-test controls behave as described.**
Reproduced independently (same config files, my own fresh output paths, not overwriting the producer's):
- Root box == excluded box, t=6.84e-4: `level 0: eval 1 closed 1 (excl 1) ... RESULT complete=True ... seconds=0.1`.
  Matches "closes in 1 box via the shortcut (0.1s)".
- Same box, t=7e-4: raises `AssertionError: exclude box needs t <= its own t_local`, run aborts. Matches.
- Root box stretched by 2^-20 on coordinate 0, t=6.84e-4, maxboxes=2000: run stops at the cap
  (`STOP: cap reached; open boxes 380`, `complete=False`, `closed=839`, `evaluated=2057`), with `excl` firing at
  several levels (1, 6, 11, ...) but the thin sliver staying open. No evidence of over-fire in this test. Matches.

**Claim: the running global process is healthy, single-core, within the compute rules.**
Confirmed live: PIDs 3348471/3348474/3348475 are running now, CPU affinity `2,3` (`taskset -cp`), ~94% of one
core, `VmPeak` ~436 MB (well under the 4 GB cap). (Observed niceness is 15, not the literal "10" in LOG.md's
prose; I reproduced this independently — in this environment `nice -n 10 bash -c ...` itself reports niceness 15,
so this is an environment base-offset artifact, not a rule violation or a sign the producer used a different
command than stated.)

**Claim: checkpoint/log state at session end (level 24, 2309s, open_vol 5.775e-3, excl 0).**
Confirmed: `scratch/ckpt/global_excl_6.84e-4.ckpt.json` has `depth: 25`, `stats.evaluated: 431923`,
`stats.excluded: 0`, `seconds: 2309.04`, and its embedded `config` matches `runs/global_excl_6.84e-4.json`
(checked programmatically). `runs/global_excl_6.84e-4.log`'s last line matches the checkpoint exactly. At the
time of this verification (about 6 minutes after the producer's session ended) the log had not yet advanced past
level 24 — consistent with "it may take several more hours," not a sign of a stall or crash.

## 2. My own additional checks (not in the producer's report)

**Independent re-derivation of the Tier-X reference numbers, by a different method.** The producer's RESULT.md
and LOG.md cite F_S(FCC)=F_S(BCC)=9.199e-4 and F_S(mcc)=6.8454e-4 at beta=1.327152, sourced from F8-A2's
`nm_float.py`/`explore_float.py` (a numerical minimiser, Tier X). I recomputed these from scratch with a brute-force
double-precision theta-series sum (plain numpy, vector range |z|<=10, no Arb, no cert2/cert3 code, no
frustopt minimiser code) using the explicit FCC Gram matrix `2^(-2/3) * [[2,1,1],[1,2,1],[1,1,2]]` (covolume 1) and
the mcc reduced parameters quoted in CERTIFICATE.md (a=b=1.20710678, g12=g13=0.5, g23=-0.20710678, c solved from
det=1):
- theta_FCC(beta) = 1.0629443302860133, matching the Arb-certified upper bound 1.062944330286015 to 13 digits.
- F_S(FCC) = F_S(BCC) = 9.1988e-4, matching the cited 9.199e-4.
- F_S(mcc) = 6.84544e-4, matching the cited 6.8454e-4 to 5 significant figures, and confirming F_S(mcc) > 6.84e-4
  (consistent with the local certificate's proved lower bound, and with the kill criterion not being triggered).

This is an independent cross-check, by a different numerical route, that the Tier-X numbers quoted throughout this
track (and relied on to motivate the 6.84e-4 target and to judge "no kill") are not typos or fabrications.

**Planted-fault test on the shortcut logic itself (not just the assertion, as disclosed-missing by the producer).**
I copied cert3.py to a scratch location and injected a fault: the subset test was changed from checking all 5
coordinates to checking only 4 of them (coordinate 4, `g23`, silently skipped). I then built a config whose root
box is the excluded box stretched out-of-bounds **only on coordinate 4** (the other four coordinates matching the
excluded box exactly) and ran the faulted code on it at t=6.84e-4. Result: `level 0: eval 1 closed 1 (excl 1) ...
RESULT complete=True ... seconds=0.1` — the faulted code wrongly certifies the whole box, including the sliver
that pokes out past the proven region on coordinate 4, as `complete=True` with 0 failures. This is a genuine
false certificate under the fault.

Running the SAME faulted file against the producer's actual smoke-test configs (which only ever stretch
coordinate 0) would **not** have revealed this specific fault class, because their one "stretch" control only
probes one axis. I confirm (by reading the real, undoctored `cert3.py`) that the deployed code does check all 5
coordinates symmetrically (`for j in range(5)`), so this fault is not present in the real file — this is a
methodological note about the thinness of the disclosed test coverage, not a live defect. It supports the
producer's own disclosure ("no planted-fault control was run on the new code path beyond the assertion test... this
is disclosed as a gap, not a pass") and shows that disclosure was accurate: a coordinate-omission bug, had one
existed, plausibly would have slipped past the three given controls.

## 3. Tier audit

- Phi_3 > 3e-4 [Tier B]: unchanged, pre-existing, correctly labelled, not re-claimed as new.
- F_S(G) >= 6.84e-4 on the mcc box [Tier B, local, not a Phi_3 bound]: correctly labelled; re-confirmed from the
  cited file's own stats and re-derived qualitatively (not re-run in Arb) via the double-precision brute-force
  check above (F_S(mcc)=6.84544e-4 > 6.84e-4).
- F_S(mcc)=6.8454e-4, F_S(FCC)=F_S(BCC)=9.199e-4 [Tier X]: correctly labelled as Tier X (not certified);
  independently reconfirmed by a different numerical method (section 2).
- No [A]/[C]/[L] tier is claimed for anything new this session; DOMAIN.md citations are untouched (route P2 was
  not attempted, correctly disclosed as such).
- No novelty claim anywhere in RESULT.md. Consistent with the rule.

## 4. Kill criterion

Not triggered, and I found nothing that would trigger it: no box in any of my own re-runs (smoke tests,
planted-fault test) or in the live checkpoint shows a certified margin below the claimed threshold at a feasible
lattice; the independent brute-force recomputation of F_S(FCC), F_S(BCC), F_S(mcc) is consistent with
Phi_3 >= 6.8454e-4 (mcc), not a refutation of it.

## 5. Overclaim check

None found. RESULT.md's headline, metric_final, and "what is NOT shown" sections are conservative: they state in
multiple places that no new certified bound was reached this session, that the in-progress run is not a proof,
that the shortcut has not been independently reviewed before now, and that one disclosed testing gap (no planted
fault on the new code path) exists. All of this matches what I independently found. The one thing I would add,
not change: the producer's smoke tests, while all passing as described, have a coverage blind spot (single-axis
stretch only) that my own planted-fault test exposes; this does not change the verdict because the real code
(read directly) does not contain that class of fault, but it is worth a future session's attention if `cert3.py`
is ever edited again.

## 6. Reproduction

    cd experiments/F16_followup/P
    sha256sum ../../F8_decisive/A2_phi3/cert2.py   # df5d4de4918ca93db281423101c39be0abda9784e38268d87a6be15be716cb0a
    diff ../../F8_decisive/A2_phi3/cert2.py cert3.py   # additive-only, see section 1
    ulimit -v 4000000; taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I cert3.py \
        runs/smoke_test.json /tmp/my_smoke1_out.json          # closes in 1 box via excl, 0.1s
    ulimit -v 4000000; taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I cert3.py \
        runs/smoke_test_badt.json /tmp/my_smoke2_out.json     # AssertionError
    ulimit -v 4000000; taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I cert3.py \
        runs/smoke_test_outside.json /tmp/my_smoke3_out.json  # caps at maxboxes, no over-fire
    tail -f runs/global_excl_6.84e-4.log   # check whether the in-progress run has closed

## 7. Verdict

**Accept.** The report is honest and conservative: it correctly reports no new certified statement, the baseline
Phi_3 > 3e-4 [Tier B] stands unchanged, and the in-progress run at t=6.84e-4 is correctly described as open, not a
proof. All numeric claims I could check (sha256, diff, smoke tests, checkpoint/log state, config-to-source-file
match, live process state, Tier-X reference values via an independent method) reproduced exactly as reported. The
shortcut's soundness argument holds up on inspection and under my own planted-fault probing of the real file (no
fault found in the deployed code; the disclosed gap in test coverage is real but does not currently manifest as a
bug). No kill triggered, no overclaim found.
