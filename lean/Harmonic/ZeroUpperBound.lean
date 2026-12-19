/-
Harmonic.ZeroUpperBound — Jensen-type UPPER bound for the number of zeros of an L-series in a disc.
SocrateAI Lab, 19 Dec 2026.  Producer: Claude.  PROPOSED, not independently verified; no tier set.

Mathlib DOES contain Jensen's formula (`Mathlib.Analysis.Complex.JensenFormula`:
`AnalyticOnNhd.circleAverage_log_norm`, and the inequality `AnalyticOnNhd.sum_divisor_le`).  This
file feeds it with an L-series.

Proved:
* `norm_LSeries_le_of_re_ge` : if `‖f n‖ ≤ g n`, `Σ g n n^(-σ0)` summable (n ≥ 1), `σ0 ≤ Re s`,
  then `‖LSeries f s‖ ≤ B := Σ_{n ≥ 1} g n / n^σ0`.
* `LSeries_zero_count_le` : with `σ1 < σ0 = Re c - R`, `f` summable at every `σ > σ1` (analyticity),
  `LSeries f c ≠ 0`, `0 < r < R`: the divisor sum (zeros of `LSeries f` in the closed disc of
  radius `r` about `c`, counted with multiplicity) is `≤ log (max 1 B / ‖LSeries f c‖) / log (R / r)`.
Here the "number of zeros" is `∑ᶠ u, divisor F (closedBall c r) u` (multiplicities, `ℤ`-valued).
Assumed: only the stated hypotheses.  Not claimed: a bound on the DISTINCT zeros (multiplicity is
counted, which is the stronger statement), nor any explicit B.
-/
import Mathlib

open Complex Metric Set

namespace Harmonic.ZeroUpperBound

/-- Termwise bound. -/
theorem norm_term_le {f : ℕ → ℂ} {g : ℕ → ℝ} (hg : ∀ n, ‖f n‖ ≤ g n) {σ0 : ℝ} {s : ℂ}
    (hs : σ0 ≤ s.re) (n : ℕ) :
    ‖LSeries.term f s n‖ ≤ if n = 0 then 0 else g n / (n : ℝ) ^ σ0 := by
  by_cases hn : n = 0
  · simp [hn]
  · have hn1 : (1 : ℝ) ≤ n := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hn
    have hpos : (0 : ℝ) < n := by linarith
    rw [LSeries.term_of_ne_zero hn, ite_cond_eq_false _ _ (eq_false hn), norm_div,
      Complex.norm_natCast_cpow_of_pos (Nat.pos_of_ne_zero hn)]
    have h1 : (n : ℝ) ^ σ0 ≤ (n : ℝ) ^ s.re := Real.rpow_le_rpow_of_exponent_le hn1 hs
    have h2 : 0 < (n : ℝ) ^ σ0 := Real.rpow_pos_of_pos hpos _
    exact div_le_div₀ ((norm_nonneg _).trans (hg n)) (hg n) h2 h1

/-- **Sup bound** `‖F‖ ≤ Σ g n n^(-σ0)` on `Re s ≥ σ0`. -/
theorem norm_LSeries_le_of_re_ge {f : ℕ → ℂ} {g : ℕ → ℝ} (hg : ∀ n, ‖f n‖ ≤ g n) {σ0 : ℝ}
    (hsum : Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ0))
    {s : ℂ} (hs : σ0 ≤ s.re) :
    ‖LSeries f s‖ ≤ ∑' n : ℕ, (if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ0) := by
  have hb : Summable (fun n => ‖LSeries.term f s n‖) :=
    Summable.of_nonneg_of_le (fun n => norm_nonneg _) (norm_term_le hg hs) hsum
  unfold LSeries
  exact (norm_tsum_le_tsum_norm hb).trans (hb.tsum_le_tsum (norm_term_le hg hs) hsum)

theorem analytic_of_summable {f : ℕ → ℂ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) :
    AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re} := by
  refine (LSeries_analyticOnNhd f).mono ?_
  intro z hz
  have hz' : σ1 < z.re := hz
  have h := (hS ((σ1 + z.re) / 2) (by linarith)).abscissaOfAbsConv_le
  show (LSeries.abscissaOfAbsConv f) < (z.re : EReal)
  refine lt_of_le_of_lt h ?_
  simp only [EReal.coe_lt_coe_iff]
  simp only [Complex.ofReal_re]
  linarith

/-- **Jensen-type zero count** for an L-series. -/
theorem LSeries_zero_count_le {f : ℕ → ℂ} {g : ℕ → ℝ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) (hg : ∀ n, ‖f n‖ ≤ g n)
    {c : ℂ} {r R : ℝ} (hr : 0 < r) (hrR : r < R) (hσ : σ1 < c.re - R)
    (hsum : Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ (c.re - R)))
    (hc : LSeries f c ≠ 0) :
    ∑ᶠ u, MeromorphicOn.divisor (LSeries f) (closedBall c |r|) u ≤
      Real.log (max 1 (∑' n : ℕ, (if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ (c.re - R))) /
        ‖LSeries f c‖) / Real.log (R / r) := by
  have hR : 0 < R := hr.trans hrR
  have hA : AnalyticOnNhd ℂ (LSeries f) (closedBall c |R|) := by
    refine (analytic_of_summable hS).mono ?_
    intro z hz
    have : |z.re - c.re| ≤ ‖z - c‖ := by simpa using Complex.abs_re_le_norm (z - c)
    have h2 : ‖z - c‖ ≤ R := by
      have := mem_closedBall_iff_norm.mp hz
      rwa [abs_of_pos hR] at this
    have := (abs_le.mp (this.trans h2)).1
    show σ1 < z.re
    linarith
  have := AnalyticOnNhd.sum_divisor_le (r := r) (R := R)
    (M := max 1 (∑' n : ℕ, (if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ (c.re - R))))
    (by rwa [abs_of_pos hr]) (by rwa [abs_of_pos hr, abs_of_pos hR]) (le_max_left _ _) hA hc ?_
  · simpa [abs_of_pos hr] using this
  · intro z hz
    have h1 : ‖z - c‖ = R := by
      have := mem_sphere_iff_norm.mp hz
      rwa [abs_of_pos hR] at this
    have : |z.re - c.re| ≤ ‖z - c‖ := by simpa using Complex.abs_re_le_norm (z - c)
    have := (abs_le.mp (this.trans h1.le)).1
    exact (norm_LSeries_le_of_re_ge hg hsum (by linarith)).trans (le_max_right _ _)

#print axioms norm_LSeries_le_of_re_ge
#print axioms LSeries_zero_count_le

end Harmonic.ZeroUpperBound
