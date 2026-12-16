# C4 verification (independent agent, 2026-12-16)

Verifier report on the producer's `RESULT.md`/`LOG.md`/`FROZEN_RULE.md`. Producer's files were not
edited. All commands run under `taskset -c 2,3 nice -n 10` with `ulimit -v 4000000`, as required.
Compute used: the existing `scratch/target/release/c4_test` binary (built by the producer, not
modified) plus independent re-runs with new seeds, and a from-scratch Python scoring script written
by this verifier (no import of `score.py` or `common.py`).

## 1. What was re-run and re-checked

1. **Re-ran the producer's own `score.py`** on `scratch/c4_out.jsonl` (the producer's original 16-point
   run). Reproduced exactly: max relative error 0.000134 at (a=14, u=0.9), 16/16 valid, kill not
   triggered.
2. **Independent scoring script** (`/tmp/indep_verify.py`, mpmath at 50 decimal digits, different
   root-finder (bisection, not a 2,000,001-point grid), different Gram-to-c/a extraction logic written
   from the geometric description in `FROZEN_RULE.md`, not copied from `score.py`/`it08_partc.py`):
   same 16 points, max relative error **0.00013366** at (a=14, u=0.9) — matches the producer's figure
   to the reported precision.
3. **Re-derived Gamma independently** at 80 decimal digits from the stated closed form
   (`r2=sqrt(2), p=2r2-8/3, f2=12r2-16, m0=(1+r2)/2, Gamma=(1+f2/p^2)/m0`): the algebra matches the
   cited source (F12-H1 `RESULT.md` section 5) exactly. The high-precision value is
   31.55634918610404553..., while the producer's hard-coded constant 31.556349186103986 is exactly
   what you get by doing the same formula in pure float64 — the two differ by ~6e-14, ordinary float64
   rounding, not an error in the formula. This does not change any conclusion (worst-case c/a shift from
   this is far below 1e-10, three orders of magnitude under the measured 1.3e-4 effect).
4. **Re-ran the Rust solver myself**, same binary, on 5 of the 16 points (including the worst case
   a=14,u=0.9, and the most extreme a=90,u=0.15) with a **third seed** (999777001, disjoint from the
   producer's 77001.. and 555333) and **2000** random starts (vs. the producer's 400 and their own
   re-check's 1200). Scored with my independent script: identical c/a to 8 decimals, identical max
   relative error 0.00013366. This is a genuine third-party reproduction, not a re-read of the
   producer's numbers.
5. **Checked the raw JSONL records directly** (not through either scoring script): at all 16 points the
   phase named `"other"` (BCT) has strictly the lowest `V` among the phases found, 0 failed starts,
   `hits` between 378 and 400 out of 400 (i.e. the vast majority of random starts converge to this same
   point), `grad_rel` ~1e-13 to 1e-12, and `hess_over_V[0]` large and positive at every point (tens to
   thousands). This is a well-converged, well-attested local minimum at every tested point, not a
   fragile or rare find.
6. **Independently checked the overlap claim** against the full `family_v2.jsonl` (66 records, not
   just the 28 BCT ones), by direct script, not reusing the producer's check: confirmed a-values in the
   full dataset are exactly {2,6,12,16,24,40}, the 28 BCT records are exactly at a in {12,16,24,40}, and
   none of the 16 new (a,u) pairs collide with any of the 66 original records or their a-values.
7. **Checked `rust/frustopt` was not modified**: `git status`/`git log` on `rust/frustopt/src/phase.rs`
   shows no local changes; `rustrun/Cargo.toml` is a path dependency on the same unmodified crate, and
   the `w = u * a^(-1.5)` convention in `c4_test.rs` matches `phase_e.rs`'s own `family` subcommand and
   F11's own stated grid convention in `RESULT_E.md` line 129 exactly.
8. **Adversarial extra points** (not in the producer's set, chosen by this verifier): tested
   a=13.75 (exactly at F11-E's reported transition a_s), both sides of u=1, plus a=13.76 u=0.5, a=11
   u=2, a=12 u=5 (below the prereg's a>=12 floor / the rule's own a>10.045 floor), and a=100 u=0.05 (at
   the prereg's upper edge). Results: at a=13.75, u=1 the ground state is `mcc` (not BCT) — correctly
   not a valid test point, consistent with FROZEN_RULE.md's stated handling of "wrong phase" points.
   a=13.76,u=0.5 landed on FCC and a=11,u=2 / a=12,u=5 landed on BCC — also correctly not BCT, and
   correctly would be excluded rather than silently forced. The three points that did land on BCT
   (13.75/0.99, 13.75/1.01, 100/0.05) gave relative errors of 1.2e-5, 1.3e-5, 2.2e-5 — small, consistent
   with the main result, and not cherry-picked by the producer (I chose them). This is evidence against
   "the 16 points were lucky" without being a full adversarial search.
9. **Checked no commit/push happened**: `experiments/F16_followup/` is untracked in `git status`, no
   new commits touch it, and `scratch/` is covered by `.gitignore` line 24
   (`experiments/F16_followup/*/scratch/`), confirmed by `git check-ignore -v`.
10. **Checked the Gamma-matches-28-point fit claim is consistent with its own source**: F12-H1
    `RESULT.md` section 5 states the post hoc linear law's own residual is 0.0011 absolute at a=40 (3e-5
    for 0.5<=u<=2), 0.0038/0.0005/0.0006 at a=12/16/24. `FROZEN_RULE.md` and `RESULT.md` cite these
    correctly. F12-H1's own second-agent `VERIFY.md` (section 5) had already independently reproduced
    these same 0.0038/0.0005/0.0006/0.0011 numbers with a different extraction method (N, N* from the
    Gram matrix directly, not the producer's `bct()` geometric formula) — so the baseline this track
    compares against, and the `bct_ca`/`bct()` Gram-to-c/a function reused unchanged by `score.py`, both
    already carry an independent-agent cross-check from the prior wave, which this track's own
    `score.py` (and my from-scratch reimplementation) is consistent with.

## 2. Tier check

- **[X]** (float Rust solver, float/high-precision-float root scoring): correctly the only tier
  claimed for the main result, and correctly disclaimed as not a proof (no global-optimality
  certificate on the 16 points; a systematic blind spot of the multistart method is not ruled out,
  only checked by re-solves — true both for the producer's and for my own independent re-solve).
- **[L]** (the frozen rule's source): verified by direct comparison, `FROZEN_RULE.md`'s functional form
  and Gamma formula are copied character-for-character from F12-H1 `RESULT.md` section 5 and
  `it08_partc.py`; confirmed by reading both files directly.
- **[C]** (Gamma's closed-form algebra): verified independently at 80 decimal digits; the algebra is
  correct. The claim is about the *algebra*, not extra precision beyond float64, and that is exactly
  what is shown — no overclaim.
- No [B]/[B*] (interval-certified) claim is made anywhere in this track's RESULT.md, and none should
  be: no Arb/interval arithmetic was used on the Rust solve or the arc-root scoring, in either the
  producer's work or mine.
- No novelty claim is made or implied.

## 3. Planted-fault / overclaim search — outcome

- Re-derived every number in the producer's headline table from the raw JSONL independently: all
  match.
- Looked for silent exclusion / cherry-picking of inconvenient points: none found; all 16 chosen points
  are valid BCT tests, matching the raw records, and my own additional adversarial points behave the
  same way (small valid-point errors, correct exclusion of non-BCT ground states).
- Looked for a wrong-sign or wrong-constant substitution (the known historical bug class in this exact
  family of rules, per F12-H1 section 5's own note about the sign error in H1(c) as originally written):
  `score.py` and `FROZEN_RULE.md` use the corrected sign (`N*(t) - N(t)`, matching `P_lin`/`ts` in
  `it08_partc.py`), not the originally-written wrong sign. Confirmed by direct comparison of both files.
- Looked for a mismatch between the frozen rule's domain requirement (`pi*a > Gamma`, i.e. a > 10.045)
  and the tested range: all 16 points have a >= 13, inside the domain; correctly disclosed.
- The one phrasing imprecision found (not a numerical error): the producer's `headline` field compares
  the new test's *relative* error (0.000134) against the original fit's *absolute* residual (0.0011) and
  calls the new result "an order of magnitude below" it. The two are stated in different units in
  `metric_final` (disclosed there as "(absolute)" for the 0.0011 figure), but the headline sentence reads
  as a direct magnitude comparison. Since c/a is of order 1.2 here, relative and absolute residuals are
  within ~20% of each other in this specific regime, so the comparison is not misleading in substance
  (0.000134 is genuinely far below the original fit's own fit-sample residual by either measure, roughly
  6-8x on a strict apples-to-apples relative basis, not exactly 10x), but a careful reader should treat
  "order of magnitude" in the headline as approximate, not as a rigorously computed ratio. This is a
  nit, not a correctness issue, and does not affect the kill decision (0.000134 vs threshold 0.01, a
  genuine ~75x margin either way).

## 4. Verdict

**Confirmed, no kill, no overclaim found.** The out-of-sample test is real: the 16 (a,u) pairs do not
overlap the original 28-point (or full 66-point) dataset; the frozen rule and Gamma were copied
unchanged, with the correct (corrected) sign; the Rust ground states are well-converged genuine minima
(checked via hits/grad_rel/hess_over_V, not just the lowest reported V); the scoring arithmetic is
correct (reproduced independently with different code, different precision, and a third random seed);
and the kill criterion (max relative error > 0.01) is not met by a wide margin (observed max 0.000134,
about 75x under threshold) on this Tier [X] test. The producer's "what is NOT shown" section is honest
and complete: no certification was attempted or implied, and the 16 points were producer-chosen (not
adversarial or random), which is disclosed, not hidden. C4 in its current frozen form survives this
genuine out-of-sample test; no refit is warranted or was performed.

**Headline I can endorse:** "The frozen Bain-selection rule N*(t)-N(t) = log(u)/(pi*a - Gamma),
Gamma = 31.556349186103986 (unrefit, copied from F12-H1), predicts the Rust-solver BCT ground state's
c/a to within 0.000134 relative error on 16 new (a,u) pairs (a in [13,90], none overlapping the original
28-point fit set), independently re-solved and re-scored by a second agent with different code, a third
random seed, and higher-precision arithmetic, with matching results. Tier [X] only; no certification;
the kill threshold of 0.01 relative error is not approached (margin ~75x)."

## 5. Reproduction (verifier's own checks)

    cd experiments/F16_followup/C4
    export CARGO_TARGET_DIR=$(pwd)/scratch/target
    BIN=$(pwd)/scratch/target/release/c4_test
    ulimit -v 4000000
    # reproduce producer's score:
    taskset -c 2,3 nice -n 10 python3 -I score.py scratch/c4_out.jsonl
    # independent third-seed re-solve (this verifier):
    taskset -c 2,3 nice -n 10 $BIN scratch/verify_indep.jsonl 2000 999777001 14,0.9 13,0.93 90,0.15 30,1.9 70,4
    # score with the verifier's own from-scratch mpmath script (not included in this directory;
    # logic: bisection root-find of (Ns(t)-N(t)) - log(u)/(pi*a-Gamma) on t in [1,sqrt2] at 50 dp,
    # and an independent bct_ca extraction from the Gram matrix), run via:
    taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I <verifier_script.py> scratch/verify_indep.jsonl
    # overlap check against the full 66-record dataset:
    taskset -c 2,3 nice -n 10 python3 -I -c "import json; recs=[json.loads(l) for l in open('../../F11_rust_phase/runs/family_v2.jsonl')]; print(sorted(set(r['a'] for r in recs)))"

No files in `C4/` were modified by this verification; new files produced by the verifier
(`scratch/verify_indep.jsonl`, `scratch/adversarial.jsonl`) are inside the existing git-ignored
`scratch/` subdirectory. Nothing was committed or pushed.
