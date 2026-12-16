# LEECH_M3_VERIFY — independent verification of `LeechZeroExist.lean` (R3), `LeechEM.lean` (R2), `LeechEncl.lean` (R1)

Verifier: a Claude Code agent that wrote none of the three files, 16 Dec 2026. Target commit `91d8550`
(R3 `2e4574d`, R2 `ae29c85`, R1 `91d8550`).

**Verdict: accept_with_notes.** Status of every theorem stays **proposed tier A (awaiting review)**: only Xav can
promote (AGENTS.md rule 3). **No Leech zero is proved by these files.**

## 1. Fresh-clone rebuild

Clone in `/mnt/data/xdev-cache/leech-olean/verify4/clone`, `ROOT=<clone>/lean`. Recipe: `lc_v4.sh`, a copy of
`lean/lc_leech.sh` whose only change is `OUT` (private olean directory, so no producer olean is reused). One Lean
process at a time, `taskset -c 2,3`, `nice -n 19`, no lake. Log `logs/v4_build.log`.

```
== LeechCoeff
rc=0 seconds=20
== LeechZeroExist
rc=0 seconds=18
== LeechEM
rc=0 seconds=32
== LeechEncl
rc=0 seconds=34
== LeechTau
rc=0 seconds=48
== LeechM2b
rc=0 seconds=56
== LeechZeta
rc=0 seconds=8
== LeechHecke
rc=0 seconds=19
DONE
```

No errors and no warnings; `LeechEM` prints one informational `Try this: ring_nf`.

Grep for `sorry|native_decide|axiom|opaque|implemented_by|unsafe|set_option|extern|admit|ofReduceBool|macro|elab|
syntax|notation` on the eight Leech sources: one hit, the docstring of `LeechEncl.lean` saying "no `native_decide`".
The commits `2e4574d`, `ae29c85`, `91d8550` touch only the new file and `LEECH_M3_LOG.md`; `b89a084` adds
`LEECH_TOOLS.md`. `LeechZeros.lean` (which contains `sorry`) is not touched and not imported by any of these modules.

## 2. Axioms

Every constant of the `FrustratedOptimality.*` modules (auxiliary ones included, eight modules imported):

```
constants=537 bad=[] axiomsUnion=[Quot.sound, Classical.choice, propext]
```

(`bad` collects unsafe, axiom, opaque and `implemented_by` constants.)

`#print axioms` on all 76 `theorem`/`lemma` declarations of the three files, verbatim
(`logs/v4_AuditV4.log`, `rc=0 seconds=347`):

```
'FrustratedOptimality.ZeroExist.exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_linear_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.norm_sub_sub_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_deriv_approx' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.exists_zero_of_second_deriv_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_sub_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.ZeroExist.nonvacuity_sq_add_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_diffContOnCl' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_exists_zero_of_norm_lt_on_sphere' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.leech_exists_unique_zero_of_deriv_approx' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.nat_add_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.continuousOn_cpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.hasDerivAt_cpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.poch_succ' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_bernoulli_parts' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.integral_cpow_eq_trapezoid' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.abs_bernoulliFun_two_mul_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.intervalIntegrable_rpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sum_integral_rpow_add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_integral_rpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_integral_bernoulli_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_emPiece_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.exists_bernoulliFun_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_tsum_emPiece_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.summable_natAdd_cpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_emPiece_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.tsum_natAdd_cpow_eq_of_one_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub_of_one_lt_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.differentiable_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.differentiableOn_tsum_emPiece' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.riemannZeta_eq_emMain_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le_of_bound' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_emMain_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.norm_riemannZeta_sub_two_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.EM.sanity_zeta_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.forceNat_eq' does not depend on any axioms
'FrustratedOptimality.Encl.forceInt_eq' depends on axioms: [propext]
'FrustratedOptimality.Encl.force_eq' depends on axioms: [propext, Quot.sound]
'FrustratedOptimality.Encl.abs_div_sub_ediv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_round_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.natCast_div_add_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_center_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.norm_scaled_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofInt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_ofFrac' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.add' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.divNat' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_taylor' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expSmall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_sqIter' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_expBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.abs_re_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.abs_im_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_rexp_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cisBall_mem' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_cos_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_sin_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_logBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.abs_log_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.mem_cpowOfLog' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.Mem.cpow_mul' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_sub_le_of_closeTo' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.norm_cpow_sub_le_of_checkAuto' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.cos_sin_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.rexp_sub_le_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cpow_fifty_shift' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Encl.demo_cos_sin_two_hundred' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## 3. Statement meaning

**R3.** The conclusions are `∃ z ∈ ball c r, f z = 0` (or the closed disk) for the given `f`, with `DiffContOnCl` and
`0 < r`. The Leech bridges are about `LSeries leechCoeff` and also return `LSeriesSummable` at the zero, so the zero
is not the junk value of a divergent series. Hypotheses are satisfiable: the two `nonvacuity_*` theorems give proofs
on polynomials; for Leech, floating point (mpmath, not a proof) gives at c = 12.38401494645 + 23.32995957480 i
|Z(c)| = 1.15e-10, |Z'(c)| = 19.80, |Z''(c)| = 38.9, with a zero at distance 5.8e-12, so
`leech_exists_unique_zero_of_deriv_approx` can be met with r = 1e-6. Uniqueness is only in that closed disk.

**R2.** `riemannZeta` is Mathlib's; `emMain`, `poch`, `emTerm` were printed and match the docstring. Region:
N ≥ 1, m ≥ 1, `1 - 2m < w.re`, `w ≠ 1`. Spot check (mpmath, 80 digits, `num/num.py`): ten points
(including c, c − 11, w = −6.5 + i, w near 1), N ∈ {1,2,5,20,30}, m ∈ {1,2,3,6,10} inside the region: the inequality
holds everywhere; largest ratio error/bound 0.974, so the bound is not slack by construction.

**R1.** `Mem p B z` is `‖z·2^p − (x + y i)‖ ≤ r`: an actual bound. The **Lean definitions themselves** were run with
`#eval` (`Eval.lean`) and compared with mpmath at 1500 digits (`chk.py`): 32 enclosures (n^(−s) for n from 1 to 1000,
negative and large s, cos/sin up to 10^6/3, exp from −200 to 200, three deliberately low-precision cases) all contain
the true value; `logOK` returns true in all n^(−s) cases. Relative radius of n^(−s) at p = 200: about 1e-53 (n = 2) to
3e-23 (n = 1000). The three demo constants are also correct numerically.

## 4. Mutants (`/mnt/data/xdev-cache/leech-olean/mutants4/`, all fail, rc=1)

| Mutant | Change | Failure |
|---|---|---|
| `V1_em_denom` | main R2 bound: denominator `w.re+2m−1` → `w.re+2m` (stronger claim) | `assumption` fails |
| `V2_closeTo_no_radius` | `closeTo` ignores the ball radius (unsound checker) | type mismatch in `norm_sub_le_of_closeTo` |
| `V3_bridge_halfplane` | Leech disk allowed down to `11 < c.re − r` | type mismatch |
| `V4_demo_centre_off_1e-54` | claimed centre of 50^(−s) moved by 1e-54, tolerance 1e-55 | rejected by the kernel |

## 5. Is M3 (first certified Leech zeta zero in Lean) now feasible?

**Yes, in my judgement; it is not done.** The three bricks cover zero existence, ζ, and certified n^(−s). The
following are **estimates** from floating point plus kernel timings, not from a run of the full certificate.

Still missing:
1. a bound on `‖LSeries leechCoeff‖` on a larger disk (from `a3_le` and a p-series bound), then Cauchy
   (`Complex.norm_deriv_le_of_forall_mem_sphere_norm_le`) twice for ‖f″‖;
2. a finite-difference lemma giving `a ≈ f′(c)` with a proved error (no derivative of ζ is provided by R2), from two
   evaluations at c and c + h;
3. the assembly: `emMain` in ball arithmetic (1/(w−1) as an exact rational via `mem_ofFrac`, N^(1−w) = N·N^(−w)),
   τ(n) as integers from `tau_formula`, the tail of L(Δ,s) from `norm_tau_le`;
4. the statement: `LeechZeros.lean` F1.1 uses `a := sorry`, so M3 should be stated on `leechCoeff`; matching it with the
   frozen statement is a human-gate decision.

Parameters that suffice numerically: r = h = 1e-6, N = M = 30 terms, m = 6, p = 200. Errors: Euler–Maclaurin about
1e-10 or less after the factor 65520/691, τ tail ≤ 7.9e-9. With ‖f″‖ ≤ about 8e4 (crude Cauchy bound, R = 0.2),
K is about 0.14 against |f′(c)| = 19.8, and the needed ε ≤ (‖a‖ − K) r ≈ 2e-5 is far above the achievable 1e-8.

Kernel cost, measured by the verifier (`Prof.lean`, profiler): 10 primes ≤ 30 with log supplied, one check,
**4.9 s** type checking (0.49 s per value); `demo_cpow_fifty` with the log found by Newton, **1.6 s** (producer:
0.38 s and 1.45 s). `conv5 n` and `sigma 11 n` for n ≤ 30 by `decide +kernel` pass in a file of 10–13 s including
imports. Two s-points need about 20 `expBall` values, so about **10 s of kernel work**, under a minute for the whole
certificate file. N = 50–100 (producer's figure) is not needed.

## 6. Notes (none blocks acceptance)

- The three modules are not imported by the root `FrustratedOptimality.lean`, so building the root does not check them.
- The circle criteria of R3 need a bound at every point of the circle; for Leech the usable route is the Newton or
  affine one, which needs items 1 and 2 above.
- R1 does not reduce modulo 2π (declared deviation); it is still sound.
- R1 has no ball negation, subtraction or inverse (declared).
