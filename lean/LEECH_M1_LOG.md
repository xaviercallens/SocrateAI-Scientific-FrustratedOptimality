# LEECH_M1_LOG — milestones M0, M1 and M2a of `lean/ROADMAP_LEECH.md` §4

Session of 16 Dec 2026, producer agent (Claude Code). Nothing here is accepted: every theorem is
**proposed tier A (awaiting review)**. A second agent or Xav must rerun the build and the axiom audit.

## M0 — build recipe

`lean/lc_leech.sh` = recipe of ROADMAP §1, repo pin (Lean v4.34.0-rc2, Mathlib `85e3a25e00`), no `lake`.
Deviations from the roadmap text: `nice -n 19` (instead of 10), and `mkdir -p $OUT/logs`.
Test file (`import Mathlib.NumberTheory.LSeries.Basic`, `ArithmeticFunction.Misc`, a few `#check`): ran, 27 s.
The notation `σ` is scoped (`ArithmeticFunction.sigma`); the file uses `sigma` directly.

## M1 — `lean/FrustratedOptimality/LeechCoeff.lean` (namespace `FrustratedOptimality.Leech`)

Imports: `Mathlib.NumberTheory.LSeries.Basic`, `Mathlib.NumberTheory.ArithmeticFunction.Misc`,
`Mathlib.Analysis.PSeries` (for `sum_Ioo_inv_sq_le`). Compile time 11–17 s, peak well under the 16 GB cap.

| Theorem | Statement |
|---|---|
| `a3` (def) | `260 * (sigma 11 n - sigma 5 n) + 65520 * ∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k)` (ℕ) |
| `leechCoeff` (def) | `(a3 n : ℂ) / 3` |
| `a3_small` | `a3 1 = 0 ∧ a3 2 = 589680 ∧ a3 3 = 50319360` (`decide`, `decide +kernel`) |
| `leechCoeff_small` | `leechCoeff 1 = 0 ∧ leechCoeff 2 = 196560 ∧ leechCoeff 3 = 16773120` |
| `a3_four_to_ten` | exact values a3 4 … a3 10 (`decide +kernel`; used by M2a; same as Python `Fraction` check) |
| `sigma_five_le_sigma_eleven` | `sigma 5 n ≤ sigma 11 n` |
| `leechCoeff_eq_ofReal`, `leechCoeff_im`, `leechCoeff_re_nonneg`, `norm_leechCoeff` | a(n) is real, ≥ 0, ‖a(n)‖ = a3 n / 3 |
| `sigma_le_two_mul_pow` | `2 ≤ k → (sigma k n : ℝ) ≤ 2 * n ^ k` (via Σ 1/d² ≤ 2, `Nat.sum_div_divisors`) |
| `conv_le` | convolution ≤ n¹¹/256 (k(n−k) ≤ n²/4) |
| `a3_le` | `(a3 n : ℝ) ≤ 777 * n ^ 11` |
| `norm_leechCoeff_le` | `‖leechCoeff n‖ ≤ 259 * (n : ℝ) ^ 11` |
| `leechCoeff_LSeriesSummable` | `12 < s.re → LSeriesSummable leechCoeff s` |

No `sorry`, no `native_decide`, no `axiom` in the file (`grep`).

## Exact commands a verifier must rerun

```bash
cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality
lean/lc_leech.sh lean/FrustratedOptimality/LeechCoeff.lean FrustratedOptimality.LeechCoeff
# axiom audit (writes nothing to the repo):
A=/mnt/data/xdev-cache/leech-olean/Audit.lean
{ echo "import FrustratedOptimality.LeechCoeff"; echo "open FrustratedOptimality.Leech"
  for t in a3_small leechCoeff_small a3_four_to_ten sigma_five_le_sigma_eleven leechCoeff_eq_ofReal \
    leechCoeff_im leechCoeff_re_nonneg norm_leechCoeff sigma_le_two_mul_pow conv_le a3_le \
    norm_leechCoeff_le leechCoeff_LSeriesSummable; do echo "#print axioms $t"; done; } > $A
lean/lc_leech.sh $A
```

## `#print axioms` output (M1)

```
'FrustratedOptimality.Leech.a3_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_four_to_ten' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_five_le_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_ofReal' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_im' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_re_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_le_two_mul_pow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.conv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Caveats for the reviewer

- Raw `lean` does not check that an imported olean matches its source; the audit above imports the olean the first
  command just wrote. A clean audit (ROADMAP §1 note c) rebuilds from a fresh clone.
- These are statements about Σ a(n) n^{-s} with a(n) given by the σ-formula. The identity with
  (65520/691)(σ₁₁ − τ) (M1b) and with the Leech theta series (M5) is not proved here.
- `LeechZeros.lean` is untouched (replacing its `a` is a human gate).

## M2a — no zero in Re s ≥ 14 (same file, second commit)

Main theorem: `leech_LSeries_ne_zero_of_fourteen_le_re {s : ℂ} (hs : 14 ≤ s.re) : LSeries leechCoeff s ≠ 0`.
Summability on that region is `leechCoeff_LSeriesSummable` (12 < s.re), so the statement is not a junk value.

Argument (rational only, as in the roadmap, with one simplification):
‖Z(s)‖ ≥ 2^{−σ}(196560 − Σ_{n≥3} a(n)(2/n)^σ) and (2/n)^σ ≤ (2/n)^{14} for σ ≥ 14 (`norm_term_le_bw`).
Weights `bw n = a(n)(2/n)^14` (n ≥ 3). Finite part n = 3..10 ≤ 112624 (`bw_finite`, exact values of
`a3_four_to_ten`, `norm_num`; Python gives 112623.18). Tail: `bw n ≤ 259·2^14/n^3` (`bw_tail_le`), and
Σ_{k<N} 1/(k+11)^3 ≤ 1/110 − 1/(11(N+10)) by induction (`cube_tail`).
**Deviation from the roadmap:** the tail uses the cruder telescoping 1/n³ ≤ (1/11)·1/((n−1)n) (sum 1/110) instead
of 1/((n−1)n(n+1)) (sum 1/220). Total bound 112624 + 259·2^14/110 ≈ 151201.2 < 196560 (margin ≈ 45359), so the
coarser tail is enough. Partial sums are bounded for every N (`bw_partial`), and `Real.tsum_le_of_sum_range_le` /
`summable_of_sum_range_le` give the tail bound without a separate summability proof of `bw`.

Additional audit theorems: `bw_finite bw_tail_le cube_tail bw_partial norm_term_le_bw
leech_LSeries_ne_zero_of_fourteen_le_re` (add them to the `for t in …` list above).

```
'FrustratedOptimality.Leech.bw_finite' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_tail_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.cube_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_partial' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_term_le_bw' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_ne_zero_of_fourteen_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

Full file compile: 17 s (`rc=0`, no warnings). The M1 theorems keep the same axiom output with the full file.
Left open: M1b, M2b–M2e (see ROADMAP §3); the gate on `LeechZeros.a` (§5).
