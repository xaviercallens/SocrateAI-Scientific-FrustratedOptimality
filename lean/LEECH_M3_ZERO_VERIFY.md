# LEECH_M3_ZERO_VERIFY — independent verification of `LeechZero1.lean` (commit 0da5c8b)

Verifier agent (Claude Code), 16 Dec 2026. I wrote none of the verified files.

## Verdict: accept_with_notes — proposed tier A (awaiting review)

The two main theorems say what the producer reports, rebuild from a fresh clone, and use no axiom outside
`propext, Classical.choice, Quot.sound`. No tier is promoted here; that is a human decision.

## 1. Fresh-clone rebuild

Clone of HEAD 0da5c8b in `/mnt/data/xdev-cache/leech-olean/verify5/clone`, `ROOT=<clone>/lean`. Build script
`verify5/lc_v5.sh` is `lean/lc_leech.sh` with one change (`OUT=verify5/olean`), so no earlier project olean can be
picked up. Mathlib and the other packages are the existing pinned oleans (not rebuilt). One Lean process at a time.

| Module | rc | seconds |
|---|---|---|
| LeechCoeff | 0 | 19 |
| LeechZeroExist | 0 | 16 |
| LeechEM | 0 | 31 |
| LeechEncl | 0 | 37 |
| LeechTau | 0 | 51 |
| LeechZeta | 0 | 10 |
| LeechHecke | 0 | 20 |
| LeechZero1 | 0 | 126 |

`LeechEM` emits one informational "Try this: ring_nf" message; `LeechZero1` emits nothing.
Log `logs/v5_build.log`.

Source grep on the 8 modules for `sorry native_decide axiom opaque implemented_by unsafe extern admit ofReduceBool
set_option macro elab syntax notation initialize run_cmd debug`: two hits, both header comments saying
"no `native_decide`". Environment sweep (`verify5/Sweep.lean`) over all 475 constants declared in the 8 modules:
175 theorem constants (including auto-generated ones), no axiom, opaque, unsafe, `implemented_by` or `extern`
declaration; union of axioms = `[Quot.sound, Classical.choice, propext]`.

## 2. Reading of the statements

- `LSeries` is Mathlib's (`∑' n, term f s n`, `term f s 0 = 0`), `LSeriesSummable f s = Summable (term f s)`,
  `leechCoeff` is `FrustratedOptimality.Leech.leechCoeff` (checked with `pp.all`).
- `a3 n = 260 (σ₁₁ n − σ₅ n) + 65520 Σ_{0<k<n} σ₅ k σ₅ (n−k)`, `leechCoeff n = a3 n / 3`. `LeechCoeff.lean` has only
  been appended to since its M1 commit 5879e50 (diff starts after the definitions and the summability theorem).
  `LeechZeros.lean` is unchanged since the initial commit.
- Own restatement `Verif.restated` (`verify5/Audit.lean`): with the σ-formula written out, there is `s` with
  `12 < s.re`, inside the claimed rectangle, `Summable (term av s)`, `HasSum (term av s) 0` and `LSeries av s = 0`.
  So the zero is not the junk value of a divergent series. `av 2 = 196560`, so the series is not identically zero.
- The rectangle 12.384 < Re s < 12.385, 23.3299 < Im s < 23.3300 lies inside the box of the frozen F1.1. F1.1 itself
  stays open (its `a` is `sorry`): replacing `a` by `leechCoeff` is a human-gate statement change.
- Not proved in Lean: that a(n) counts Leech vectors (M5), uniqueness of the zero, F1.2 (M4).
- `LeechZero1` is not imported by the root `FrustratedOptimality.lean`: a root build does not check it.

## 3. Numerical confirmation (Arb, own code, `verify5/num/chk.py`; tier B material, not part of the proof)

- τ(n), n ≤ 4000, from the q-product q∏(1−qⁿ)²⁴ (Jacobi cube raised to the 8th power).
- For n ≤ 300 the Lean σ-formula equals the coefficients of E₄³ − 720 Δ (exact integers), and 691 a = 65520 (σ₁₁ − τ).
- |Z(c0)| = 1.1546e-10, |Z(c0 + 4·10⁻⁶)| = 7.9207e-5, slope −18.416837 + 7.2752309 i (matches the producer).
- Krawczyk on the square of half-side 2·10⁻⁶ around c0: a zero at
  12.384014946 ± 9·10⁻¹⁰ + i (23.329959575 ± 7·10⁻¹⁰).
- Argument principle on the boundary of the claimed rectangle: winding number 1.00000000 ± 3·10⁻¹⁰, so exactly one
  zero there (Arb, not Lean).
- Truncation: Deligne's bound |τ(n)| ≤ d(n) n^{11/2} ≤ 2 n⁶ (used in this script only).

## 4. Mutants (`/mnt/data/xdev-cache/leech-olean/mutants5/V5_*.lean`, log `logs/v5_mutants.log`)

| Mutant | Change | Result |
|---|---|---|
| A_centre | centre moved by 10⁻⁵ in Im, consistently (certificate, c0, c0_im) | rc=1, `certificate_ok`: `decide +kernel` rejects |
| B_noEMerr | Euler–Maclaurin remainder of ζ(s) removed from the ball | rc=1, type mismatch in `mem_zBall` |
| C_tau29 | τ series cut at n = 29, tail bound unchanged | rc=1, `mem_zBall` not proved (heartbeat timeout in `whnf`, weaker evidence than a type error) |
| D_box | claimed box moved to 12.385 < Re s < 12.386 | rc=1, `linarith` fails in the final theorem |

4/4 fail.

## 5. Attribution and what may be claimed

Sources as recorded and re-read in `literature/F4_VERIFY.md` (I did not re-read the papers in this pass):

- Existence of infinitely many zeros of this function with Re s > 12 is a theorem of Nakamura and Pańkowski
  (J. Math. Anal. Appl. 433 (2016), cor. 1.6). The existence of a zero beyond the abscissa is therefore **not new**.
- Proskurin (Zap. Nauchn. Semin. POMI 404 (2012) 214–221) computed 3.2·10⁶ zeros (Im s ≤ 1 845 107, real parts
  between 11.13 and 12.85), without certification and without a table. Numerical zeros of this function are
  **not new** either; this one is in his height range.
- What this file adds: a Lean-kernel-checked certificate locating one explicit zero of the σ-formula series, with
  convergence at that point. Nothing more. In particular it is not a new theorem about the distribution of zeros,
  and no search was made for earlier formalisations, so no "first formal proof" claim is supported.

## Notes for the producer / Xav (not blocking; I edited nothing)

1. Neither the header of `LeechZero1.lean` nor `LEECH_M3_ZERO_LOG.md` cites Nakamura–Pańkowski or Proskurin. Add the
   citation before any external use.
2. The log title says "first Leech zero in Lean". Read it as "first in this repository".
3. The report's "38 theorems" counts the source declarations; the environment holds more (auto-generated lemmas).
4. The paper should receive this only after the human gate.

## `#print axioms`, verbatim (all 175 theorem constants of the 8 modules, plus the two verifier statements)

```
'Verif.restated' depends on axioms: [propext, Classical.choice, Quot.sound]
'Verif.nonzero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.abs_bernoulliFun_two_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.continuousOn_cpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.differentiableOn_tsum_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.differentiable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.exists_bernoulliFun_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.hasDerivAt_cpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_bernoulli_parts' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_cpow_eq_trapezoid' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.intervalIntegrable_rpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.nat_add_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_emPiece_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_integral_bernoulli_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le_of_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_two_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_tsum_emPiece_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.poch_succ' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub_of_one_lt_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sum_integral_rpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_integral_rpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_natAdd_cpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_natAdd_cpow_eq_of_one_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Ball.mk.inj' does not depend on any axioms
'FrustratedOptimality.Encl.Ball.mk.injEq' depends on axioms: [propext]
'FrustratedOptimality.Encl.Ball.mk.sizeOf_spec' does not depend on any axioms
'FrustratedOptimality.Encl.Mem.abs_im_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.abs_re_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.cpow_mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.divNat' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.norm_scaled_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_cos_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_div_sub_ediv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_log_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_rexp_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_sin_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cisBall_mem' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cos_sin_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cos_sin_two_hundred' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty_shift' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.forceInt_eq' depends on axioms: [propext]
'FrustratedOptimality.Encl.forceNat_eq' does not depend on any axioms
'FrustratedOptimality.Encl.force_eq' depends on axioms: [propext, Quot.sound]
'FrustratedOptimality.Encl.mem_cpowOfLog' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expSmall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_logBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofFrac' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofInt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_sqIter' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_taylor' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.natCast_div_add_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_center_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_checkAuto' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_round_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_sub_le_of_closeTo' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.rexp_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.sqIter.eq_def' depends on axioms: [propext]
'FrustratedOptimality.Encl.taylor.eq_def' depends on axioms: [propext]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_isCuspForm' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.E₁₂_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_sq_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_pow_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_four_to_ten' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bernoulli_twelve' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_finite' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_partial' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_tail_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.conv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.cube_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_ofReal' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_sigma_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_smul_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_im' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_re_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_diffContOnCl' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_eq_zeta_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_ne_zero_of_fourteen_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leech_exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leech_exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_le_exp' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le_of_mem_fd' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_petersson_discriminant' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_tau_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_term_le_bw' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_six_mul_exp_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_five_le_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_le_two_mul_pow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_formula' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_three' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.Good.snoc' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.Step.comp.inj' does not depend on any axioms
'FrustratedOptimality.Zero1.Step.comp.injEq' depends on axioms: [propext]
'FrustratedOptimality.Zero1.Step.comp.sizeOf_spec' does not depend on any axioms
'FrustratedOptimality.Zero1.Step.one.sizeOf_spec' does not depend on any axioms
'FrustratedOptimality.Zero1.Step.prime.inj' does not depend on any axioms
'FrustratedOptimality.Zero1.Step.prime.injEq' depends on axioms: [propext]
'FrustratedOptimality.Zero1.Step.prime.sizeOf_spec' does not depend on any axioms
'FrustratedOptimality.Zero1.analytic_leech' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.bernoulli_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.c0_im' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.c0_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.certificate_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.certificate_values' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.diffContOnCl_of_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.emMain_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.emTerm_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_exists_zero_re_gt_twelve' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_zero_near' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_corrBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_emBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_invBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_neg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_sumB' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_widen' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_zBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_deriv2_leech_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_deriv_leech_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_le_of_sq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_leech_LSeries_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_poch_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_slope_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_tau_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_value_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_zeta_sub_emMain30' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.poch_add_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.powsGo.eq_def' depends on axioms: [propext]
'FrustratedOptimality.Zero1.powsGo_spec' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.re_ge_of_dist' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.slope_data' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.sumB.eq_def' does not depend on any axioms
'FrustratedOptimality.Zero1.sum_rpow_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.sum_term_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tail_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tauCheck_all' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tau_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_deriv_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_linear_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_second_deriv_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_add_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_sub_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.norm_sub_sub_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
```
