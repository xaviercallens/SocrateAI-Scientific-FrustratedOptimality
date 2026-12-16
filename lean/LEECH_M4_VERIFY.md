# LEECH_M4_VERIFY — independent verification of `LeechM4.lean` (commit 0b79734)

Verifier agent (Claude Code), 16 Dec 2026, 22:26 to 22:42 CET (night profile). I wrote none of the
verified files (`LeechM4.lean`, `LEECH_M4_BUDGET.md`, `LEECH_M4_LOG.md`, `leech_m4_budget.py`).

## Verdict: accept — proposed tier A (awaiting review)

M4 is closed for the series `LSeries leechCoeff`. The main theorem says what the producer reports. It is
not vacuous and not weakened: the imaginary parts are unbounded, the real parts lie in the stated window,
and every zero is a point of absolute convergence. It rebuilds from a fresh clone with rc=0 and no
warnings, a leanchecker replay passes, and it uses only `propext, Classical.choice, Quot.sound`. My own
python-flint computation reproduces the producer's budget table. All 7 mutants fail, and the unmodified
positive control passes. This file promotes no tier. That is a human decision. The F1.2 gate also stays
open, because F1.2 is stated for `LeechZeros.a` and this proof is about `leechCoeff`.

## 1. Fresh-clone rebuild

I cloned the local repo at HEAD `0b79734` into `/mnt/data/xdev-cache/leech-olean/verifyM4/clone` and
built with `ROOT=<clone>/lean`. The build script `verifyM4/lc_v.sh` is `lean/lc_leech.sh` with two
changes:
- `OUT=verifyM4/olean`, so no earlier project olean (including the producer's `LeechM4.olean`) can be
  picked up;
- the night-profile core set, `taskset -c 1-6 nice -n 19 ionice -c3`.

Mathlib and the other packages are the existing pinned oleans (Lean v4.34.0-rc2). Exactly one Lean
process ran at a time. MemAvailable was about 21 GB before every step.

| Module | rc | seconds |
|---|---|---|
| LeechCoeff | 0 | 18 |
| LeechZeroExist | 0 | 16 |
| LeechEM | 0 | 30 (the known informational "Try this: ring_nf") |
| LeechEncl | 0 | 34 |
| LeechTau | 0 | 46 |
| LeechZeta | 0 | 7 |
| LeechHecke | 0 | 18 |
| LeechZero1 | 0 | 118 |
| LeechM2b | 0 | 55 |
| LeechM2d | 0 | 21 |
| **LeechM4** | **0** | **54**, no warning, no message |

**Kernel replay.** I ran `leanchecker -v FrustratedOptimality.LeechM4` (4.34.0-rc2, with `PATH` set to
the pinned toolchain) on the fresh olean. It returned rc=0 in 11 s. Imports are trusted, as in
`LEECH_KERNEL_REPLAY.md`.

**Hashes.**
- Fresh olean: sha256 `0e9947309a1ad623b38ee6d833a99062309dd969553b19fb06c44896d56de125`.
- Source: sha256 `8523fd32…5aeb`, identical in the clone and the working tree.

**Scope of the commits.** Commits `e9d6787` and `0b79734` only add 4 files: `LeechM4.lean`, the log, the
budget file and the budget script. `LeechZeros.lean` is unchanged since the initial commit, and
`experiments/` is not touched.

**Forbidden tokens.** A grep of `LeechM4.lean` for `sorry admit native_decide axiom opaque unsafe
implemented_by extern ofReduceBool set_option macro elab syntax notation initialize run_cmd decide` finds
nothing.

**Environment sweep.** `verifyM4/Audit.lean` sweeps the 15 constants under `FrustratedOptimality.M4`.
None is an axiom, an opaque, an unsafe definition, or `implemented_by`.

### #print axioms (verbatim, from `verifyM4/Audit.lean` on the fresh build, rc=0)

```
'VerifM4.restated' depends on axioms: [propext, Classical.choice, Quot.sound]
'VerifM4.injective_seq' depends on axioms: [propext, Classical.choice, Quot.sound]
'VerifM4.ne_zero_14' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.exists_pow_near_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.norm_natCast_cpow_neg_I_mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.natCast_cpow_neg_I_mul_nat' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.exists_height_near_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.norm_natCast_cpow_neg_I_mul_sub_one_le' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.term_add_I_mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.LSeries_almost_period' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.LSeries_zeros_unbounded' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_unbounded' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_near_M3_unbounded' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_unbounded_fine' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_zeta_infinitely_many_zeros_beyond_abscissa_leechCoeff' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_infinite' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## 2. Reading the statements

I printed the main theorem with `pp.all`. Its literals are `OfScientific.ofScientific 12384 true 3` and
`12385 … 3` in `ℝ`, that is 12.384 and 12.385. They have no hidden coercion.

- **`leech_LSeries_zeros_near_M3_unbounded` (main).** For every δ > 0 and every T ∈ ℝ there is an s with
  T < Im s, 12.384 − δ < Re s < 12.385 + δ, `LSeries leechCoeff s = 0`, and
  `LSeriesSummable leechCoeff s`.
  - The summability conjunct removes the junk-value loophole, because `LSeries` is a `tsum` that is 0
    when the series is not summable.
  - T is arbitrary, so the imaginary parts are unbounded.
  - I restated the theorem myself (`VerifM4.restated`), with the `tsum` of `LSeries.term` written out and
    summability given as `Summable ‖term‖`. It follows from the fine corollary in one line.
- **`leech_LSeries_zeros_infinite`.** The set of summable zeros with 12.383 < Re s < 12.386 is
  `Set.Infinite`. The proof is right: a finite set has bounded imaginary parts, and the fine corollary
  then gives a contradiction. `VerifM4.injective_seq` extracts an injective ℕ-indexed sequence of such
  zeros.
- **`leech_LSeries_zeros_unbounded`** (12.36 < Re s < 12.41), **`_fine`** (δ = 1/1000), and
  **`leech_zeta_infinitely_many_zeros_beyond_abscissa_leechCoeff`** (the F1.2 shape, with `leechCoeff`
  in place of `LeechZeros.a`) are direct corollaries.
- **Inputs used.**
  - `Zero1.leech_LSeries_has_zero_beyond_abscissa`: the M3 zero z0, with 12.384 < Re z0 < 12.385, already
    verified in `LEECH_M3_ZERO_VERIFY.md`.
  - `Zero1.analytic_leech`: analyticity on Re z > 12.
  - `leechCoeff_LSeriesSummable`: summability for Re s > 12.
  - `M2d.leech_LSeries_ne_zero_of_13_412_le_re` at w = 14: the series is not identically zero, verified
    in `LEECH_M2D_VERIFY.md`. My Arb value is Z(14) = 19.30018788 ± 1.2e−9.
  - In the main theorem, ε = min(δ, 1/100), and |Re s − Re z0| < ε gives the window.

### Helper lemmas (they state what they claim)

- **`exists_pow_near_one`.** For N unit complex numbers w_i and η > 0, there is q ≥ 1 with
  ‖w_i^q − 1‖ < η for every i. This is the homogeneous Dirichlet / pigeonhole recurrence on the torus.
  - The proof covers the compact closed unit ball of ℂ^N by finitely many η/2-balls. Pigeonhole on
    k ↦ w^k gives k ≠ l in the same ball. Then q = |l − k|, using |w_i| = 1 to cancel w_i^k.
  - It is correct and uses no bound on q.
- **`exists_height_near_one`.** For every N, every T > 0 and every η > 0, there is τ ≥ T with
  ‖n^(−iτ) − 1‖ < η for 1 ≤ n ≤ N. The proof takes τ = qT and w_i = (i+1)^(−iT), and uses
  `natCast_cpow_neg_I_mul_nat`.
- **`LSeries_almost_period`.** If the series is summable at a real σ, then for every δ > 0 and T > 0 there
  is τ ≥ T with ‖L(s+iτ) − L(s)‖ ≤ δ uniformly on Re s ≥ σ. This is Bohr's almost periodicity, in its
  homogeneous form.
  - The head n < M is bounded by η·S, where S = Σ‖term(σ,n)‖ and η = δ/(2(S+1)), so the head is at most
    δ/2.
  - The tail is bounded by 2·Σ_{n≥M}, which is less than δ/2.
  - This is the textbook argument (Bohr 1922; Titchmarsh, *Theory of Functions* §9.4). Read against it,
    it is correct.
- **`LSeries_zeros_unbounded`.** This is the Davenport–Heilbronn mechanism, with the minimum-modulus
  criterion of `LeechZeroExist` in place of Rouché.
  1. Isolated zeros come from `eventually_eq_zero_or_eventually_ne_zero`, plus the identity theorem on
     the connected half-plane together with the witness w.
  2. They give a circle of radius ρ around z0, inside the half-plane, on which Z has no zero.
  3. The circle is compact, so m = min‖Z‖ > 0 on it.
  4. The almost period is taken with δ = m/3, at σ = Re z0 − ρ > σ1.
  5. `exists_zero_of_approx_on_sphere`, with g = Z (so g(z0) = 0) and f = Z(· + iτ), needs
     2m/3 < m, which holds.
  6. The zero found is z + iτ with |z − z0| < ρ ≤ ε/2. Its height is ≥ τ + Im z0 − ρ > T, because
     τ ≥ max(1, T − Im z0 + ρ).

  All steps check. Remark: the hypothesis `hA` (analyticity) already follows from `hS`. It is redundant,
  which is harmless.

## 3. Independent numerics (`lean/LEECH_M4_verify_check.py`, log in `verifyM4/num/m4_recheck.log`)

My code is independent of `leech_m4_budget.py`. It uses a different τ(n): the integer power series
q∏(1 − q^n)^24 up to n = 1500, instead of the σ-convolution. It has a rigorous Deligne tail ball for
L(Δ, s) and uses Newton from (12.384, 23.330) with a central-difference derivative. It also checks that
a(1) = 0, a(2) = 196560 and a(3) = 16773120 match the Lean `a3/3`. As a check of the formula, the partial
sum of a(n) n^(−14) up to 1500 is 19.30016682, close to Z(14) = 19.30018788.

- z0 = 12.3840149464501 + 23.3299595748058 i, with |Z(z0)| < 9e−15 and |Z′(z0)| = 19.8018. This z0 lies
  in the Lean windows 12.384 < Re z0 < 12.385 and 23.3299 < Im z0 < 23.3300.

| ρ | min ‖Z‖ on circle (720 pts) | m/(|Z′|ρ) | σ = Re z0 − ρ | S = Z(σ) | δ = m/6 | η | M (Lean tail bound) |
|---|---|---|---|---|---|---|---|
| 0.0005 | 0.00989605 | 0.9995 | 12.3835149 | 210.1855 | 0.0016493 | 3.9235e−6 | 1.598e16 |
| 0.001 | 0.0197824 | 0.9990 | 12.3830149 | 210.5052 | 0.0032971 | 7.8313e−6 | 2.759e15 |
| 0.005 | 0.0985239 | 0.9951 | 12.3790149 | 213.0934 | 0.016421 | 3.8529e−5 | 5.970e13 |
| 0.01 | 0.196082 | 0.9902 | 12.3740149 | 216.4073 | 0.032680 | 7.5507e−5 | 1.501e13 |

The table agrees with `LEECH_M4_BUDGET.md` to every digit shown there. The factor-3 margin holds in
every row, and the kill rule does not fire. As the producer says, the Lean proof uses none of these
numbers. They only show that the route is numerically sane and that z0 is a simple zero.

## 4. Mutants (`verifyM4/mut/`, `verifyM4/mut.log`; each is a one-statement edit of a copy of `LeechM4.lean`)

| Mutant | Change | Result |
|---|---|---|
| M1 | main: `s.re < 12.385` (drop the + δ on the upper bound) | rc=1 (linarith, l. 305) |
| M2 | `LSeries_zeros_unbounded`: `hw0 : True` (no non-vanishing witness) | errors at l. 206, 280, 300: fails |
| M3 | `LSeries_almost_period`: conclusion `≤ δ / 4` | rc=1 (linarith, l. 191) |
| M4 | `exists_pow_near_one`: `‖w i‖ ≤ 2` instead of `= 1` | rc=1 |
| M5 | infinite set in 12.383 < Re s < 12.384 | rc=1 (l. 335) |
| M6 | `exists_height_near_one`: `n ≤ N + 1` | rc=1 (omega, l. 99) |
| M7 | `exists_pow_near_one`: `1 < q` | rc=1 |
| P1 | unmodified copy (positive control) | rc=0 |

The producer's own two mutants were not repeated: they changed the lower bound and the height
interval.

## 5. What this verification does not cover

- **F1.2 (human gate).** F1.2 in `LeechZeros.lean` is stated for `LeechZeros.a`, which is still `sorry`.
  The verified theorem has the same shape for `leechCoeff`. Identifying the two is Xav's decision. M5
  (via lean-m5) relates `leechCoeff` to the lattice, but this file does not use it.
- **No density.** There is no N(T) ≫ T, and there is no bound on the heights. The pigeonhole step gives τ
  with log10 τ of order 1e14 to 1e17, which cannot be computed.
- **Unfinished bookkeeping.** `LeechM4` is not imported in `FrustratedOptimality.lean`, and the status
  rows of `LEECH_TOOLS.md` §2a and `ROADMAP_LEECH.md` are not updated. I did not change them here.

Artifacts (outside git): `/mnt/data/xdev-cache/leech-olean/verifyM4/` contains `clone/`, `olean/`,
`lc_v.sh`, `build.sh`, `build.log`, `Audit.lean`, `audit.log`, `lc_LeechM4.log`, `mut/`, `mut.sh`,
`mut.log` and `num/`.
