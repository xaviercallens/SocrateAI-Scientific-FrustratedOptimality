# M2d — log (producer)

Date: 2026-12-16. File: `lean/FrustratedOptimality/LeechM2d.lean`. Budget: `lean/LEECH_M2D_BUDGET.md`
(script `lean/leech_m2d_budget.py`). Status: **proposed tier A (awaiting review)**.

## Statement

```lean
theorem leech_LSeries_ne_zero_of_3353_div_250_le_re {s : ℂ} (hs : 3353 / 250 ≤ s.re) :
    LSeries leechCoeff s ≠ 0
```
(namespace `FrustratedOptimality.M2d`; same form as `leech_LSeries_ne_zero_of_twentyseven_halves_le_re` of
M2b), plus the decimal corollary `leech_LSeries_ne_zero_of_13_412_le_re` (`13.412 ≤ s.re`).
The series converges absolutely there (`leechCoeff_LSeriesSummable`), so this is not a junk value.

## Route

1. Dry run (Python, Arb): margin 393120·2^{−σ₀} − Z(σ₀) = 0.016025, Lean-route error 1.5·10⁻⁶, ratio ≈ 10⁴,
   30 terms. Budget fits at 13.412: no fallback to 13.42.
2. a(n) ≥ 0 and real: `term leechCoeff x n` is the real number ‖term leechCoeff x n‖ for real x
   (`term_real`), so ‖Z(σ₀)‖ = Σ ‖term‖ (`norm_LSeries_real`).
3. For n ≥ 2 and σ = Re s ≥ σ₀: a(n) n^{−σ} ≤ a(n) n^{−σ₀} · 2^{σ₀}/2^σ (`norm_term_le_shift`,
   from 2^{σ−σ₀} ≤ n^{σ−σ₀}).
4. Hence Σ_{n≠2} ‖term s n‖ ≤ (Z(σ₀) − 196560·2^{−σ₀}) 2^{σ₀}/2^σ, and Z(s) = 0 would force
   2^{σ₀} Z(σ₀) ≥ 393120.
5. Certificate (`certificate_ok`, `decide +kernel`): the ball machinery of `LeechZero1` (`powsGo`, `steps`,
   `zBall`) at w = 603/250, 100 bits; `mem_zBall_real` is `mem_zBall` with the hypotheses
   1 < Re w ≤ 3, Im w = 0 (the M3 version required Re w ≤ 2). Checked: 2^{11}(|x|+|y|+r)_Z <
   393120 (x − r)_{2^{−w}}, which gives ‖Z(σ₀)‖ < 393120·2^{−σ₀} (`norm_Z_sigma0_lt`) with
   2^{σ₀} = 2^{11}/2^{−w}.

## Builds (lc_leech.sh, taskset -c 2,3, nice 19, one Lean process)

| run | result |
|---|---|
| 1 | rc=1, 59 s: 5 elaboration errors (casts, rewrite order); `certificate_ok` accepted |
| 2, 3 | rc=1, 19 s: cast of the integer check into ℝ |
| 4 | **rc=0, 20 s** for the whole file (imports, elaboration and kernel) |
| axioms | rc=0, 6 s, output below |
| mutant | 393120 → 392900 in `certOK` (below the true value 2^{σ₀} Z(σ₀) ≈ 392945.33): rc=1, kernel rejects `certificate_ok` (`application type mismatch`, l. 110) |

Kernel time far under the 30 min kill line. Scan of the file: no `sorry`, `admit`, `native_decide`,
`axiom`, `opaque`, `unsafe`, `implemented_by` (one hit of the word `native_decide` in the header comment).
`LeechZeros.lean` untouched; `experiments/F16_followup/` untouched.

## #print axioms (verbatim)

```
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_3353_div_250_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.certificate_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.certificate_values' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_Z_sigma0_lt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.mem_zBall_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.term_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_LSeries_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_term_le_shift' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.two_cpow_neg_w0' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.w0_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.w0_add' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Notes for the verifier

* The result is about the σ-formula series `leechCoeff`; the lattice meaning is M5 (separate).
* Not added to `FrustratedOptimality.lean` (the root imports only `LeechZeros`, like the other Leech modules).
* The roadmap row "N = 600, margin 23" is superseded: the exact margin of Σ_{n≥3} a(n)(2/n)^{σ₀} against
  196560 is 174.67; the one-point route needs 30 n^{−w} enclosures.
* Suggested checks: fresh-clone rebuild (`ROOT=<clone>/lean`), rerun the budget script, more mutants
  (e.g. σ₀ moved to 3352/250 with the same certificate must fail elsewhere; a constant just inside the
  margin, e.g. 392960, should still pass).
