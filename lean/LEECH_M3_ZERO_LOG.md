# LEECH_M3_ZERO_LOG — first Leech zero in Lean (`lean/FrustratedOptimality/LeechZero1.lean`), 16 Dec 2026

Attribution: that the Leech zeta function has infinitely many zeros in Re s > 12 is a theorem of Nakamura and
Pankowski (J. Math. Anal. Appl. 433, 2016, Cor. 1.6); Proskurin (Zap. Nauchn. Sem. POMI 404, 2012) computed such
zeros numerically without certificates. What this file adds is only a kernel-checked certificate for one zero of the
sigma-formula series. "First" means first in this repository; no search for earlier formalisations of it was made.

Producer agent (Claude Code). Nothing here is accepted: every theorem is **proposed tier A (awaiting review)**.

## Result

The file closes. Namespace `FrustratedOptimality.Zero1`:

```lean
theorem leech_LSeries_has_zero_beyond_abscissa :
    ∃ s : ℂ, 12.384 < s.re ∧ s.re < 12.385 ∧ 23.3299 < s.im ∧ s.im < 23.3300 ∧
      LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s

theorem leech_LSeries_exists_zero_re_gt_twelve :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s

theorem leech_LSeries_zero_near :   -- c0 = (1238401494645 + 2332995957480 * I) / 10 ^ 11
    ∃ s : ℂ, ‖s - c0‖ < 1 / 500000 ∧ LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s
```

`leechCoeff` is the σ-formula sequence of `LeechCoeff.lean`. The lattice meaning (M5) is not proved, so "Leech"
refers to that series. `LeechZeros.lean` is not touched: matching this with the frozen F1.1 (`a := sorry`, box
12.37 < Re < 12.40, 23.31 < Im < 23.35, which the first theorem's box lies inside) is a human-gate decision.

## Method and parameters

`ZeroExist.exists_zero_of_second_deriv_bound` at c0, r = 2·10⁻⁶.

| Ingredient | Bound proved |
|---|---|
| sup of ‖Z‖ on Re ≥ 12.125 | 2331 (259 · (1 + 8), from `norm_leechCoeff_le`) |
| ‖Z″‖ on Re ≥ 12.325 | 233100 (Cauchy twice, radius 1/10) |
| Z′(c0) | slope with h = 4·10⁻⁶; `norm_slope_sub_le`: error ≤ M h; total η ≤ 17/10, ‖a‖ ≥ 19 |
| ζ(s), ζ(s−11) | Euler–Maclaurin N = 30, order 10, rational remainder `emNum M / emDen` (M = 27, 24) |
| tail of Σ τ(n) n^(−s) after n = 30 | 6 / (25 · 30⁵), from `norm_tau_le` and a telescoping bound |
| τ(n), n ≤ 30 | integer table checked against `tau_formula` by `decide +kernel` |
| n^(−s) | `expBall` at 100 bits, Taylor length 30, primes only; composites by `Mem.cpow_mul`; log candidates supplied, checked by `logOK` |
| final check | `certificate_ok : certificate = true := by decide +kernel`: ‖Z(c0)‖ ≤ 1/500000 and the slope ball |

Deviation from the parameters of the feasibility section: r = 2·10⁻⁶, h = 4·10⁻⁶ (not 10⁻⁶), order 10 (m = 5),
100 bits (not 200).

## Dry run (before the Lean work)

`lean/leech_m3_zero_dryrun.py` (Arb; M taken as 233100). Value margin: (‖a‖ − K) r / ε ≈ 26, above the required 10.
‖a‖ / K ≈ 9.5 (this is the second-derivative criterion's own slack, not the value margin). Output:

```
G 1.0149423e-9 - 4.7877470e-9j |G| [4.8941e-9 +/- 4.24e-14] err [1.3597e-6 +/- 4.48e-11] e1 [3.26e-9 +/- 1.12e-12] e2 [1.19e-9 +/- 2.48e-12] tau [9.88e-9 +/- 3.46e-12] [1.00 +/- 1.67e-4] [1.00 +/- 4.44e-3]
G -7.3666332e-5 + 2.9096136e-5j |G| [7.9204e-5 +/- 2.53e-10] err [1.3597e-6 +/- 4.51e-11] e1 [3.26e-9 +/- 1.12e-12] e2 [1.19e-9 +/- 2.48e-12] tau [9.88e-9 +/- 3.46e-12] [1.00 +/- 1.67e-4] [1.00 +/- 4.44e-3]
ref |Z(c)| [1.1546e-10 +/- 1.03e-15]
ref Z' -18.416910 + 7.2752564j
slope -18.416837 + 7.2752309j [19.8017 +/- 3.88e-5]
M 2.3310e+5 eps [1.3645e-6 +/- 4.94e-11] eta [1.6122 +/- 2.76e-5] K [2.0784 +/- 2.76e-5] |a|/K [9.527 +/- 2.70e-4] rhs [3.5447e-5 +/- 3.78e-10] rhs/eps [25.98 +/- 3.21e-3]
```

The rationals fixed in Lean are looser than the dry-run values (ε = 2·10⁻⁶, η = 17/10, ‖a‖ ≥ 19).

## Build

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality   # or a fresh clone with ROOT=<clone>/lean
for m in LeechCoeff LeechZeroExist LeechEM LeechEncl LeechTau LeechZeta LeechHecke LeechZero1; do
  lean/lc_leech.sh lean/FrustratedOptimality/$m.lean FrustratedOptimality.$m; done
lean/lc_leech.sh /mnt/data/xdev-cache/leech-olean/AuditZero1.lean   # `#print axioms` of the 38 theorems
```

`LeechZero1.lean` alone: `rc=0 seconds=120` (whole file, imports and elaboration included, so the kernel time is
below 2 min; kill criterion was 30 min), no warnings. Log `/mnt/data/xdev-cache/leech-olean/logs/zero1_build.log`.
Grep for `sorry|native_decide|axiom|opaque|implemented_by|set_option|admit|unsafe|extern|ofReduceBool`: one hit, the
header comment saying "no `native_decide`".

Producer's mutant (`/mnt/data/xdev-cache/leech-olean/mutants5/Zero1_mut.lean`): τ(14) off by one, and the claimed
bound on ‖Z(c0)‖ made 1000 times smaller; both `decide` steps are rejected (rc=1). This only shows that the checks
are not vacuous.

## `#print axioms` (log `/mnt/data/xdev-cache/leech-olean/logs/zero1_axioms.log`, verbatim)

```
'FrustratedOptimality.Zero1.sum_rpow_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_leech_LSeries_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.analytic_leech' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.re_ge_of_dist' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.diffContOnCl_of_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_deriv_leech_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_deriv2_leech_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_slope_sub_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.bernoulli_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.emTerm_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.emMain_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_poch_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_zeta_sub_emMain30' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tauCheck_all' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tau_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.tail_step' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_tau_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.sum_term_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_widen' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_neg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_sumB' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.Good.snoc' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.powsGo_spec' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.poch_add_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_corrBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_invBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_emBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_le_of_sq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.mem_zBall' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.certificate_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.c0_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.c0_im' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.certificate_values' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.norm_value_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.slope_data' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_zero_near' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Zero1.leech_LSeries_exists_zero_re_gt_twelve' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

## Left open

- Independent verification requested (fresh clone, axioms, mutants, reading of the statements): another agent or Xav.
- F1.1 as frozen in `LeechZeros.lean` is not closed (its `a` is `sorry`): human gate.
- Uniqueness of the zero is not stated here (`exists_unique_zero_of_deriv_approx` would give it on the closed disk).
- F1.2 (infinitely many zeros, M4) and the lattice meaning of a(n) (M5) are open.
- `LeechZero1` is not added to the root `FrustratedOptimality.lean`, so building the root does not check it.
