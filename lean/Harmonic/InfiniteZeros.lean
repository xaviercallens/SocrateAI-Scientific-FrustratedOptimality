/-
Harmonic.InfiniteZeros — generic "infinitely many zeros" statement from one certified zero.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  PROPOSED, not independently verified; no tier set.

Reuses `FrustratedOptimality.M4.LSeries_zeros_unbounded` (Bohr almost periodicity + minimum-modulus criterion).

* `infinite_zeros_generic`: for f : ℕ → ℂ summable at every real σ > σ1, with a zero z0 and a point w
  (both in Re > σ1) where LSeries f w ≠ 0, there are zeros with |Re s − Re z0| < ε and Im s > T, for all ε, T.
  Analyticity (hA) is DISCHARGED from Mathlib (`LSeries_analyticOnNhd` + `abscissaOfAbsConv ≤ σ1` from hS).
* `crystal_summable`: ‖f n‖ ≤ g n and g summable at every σ > 3/2 give hS with σ1 = 3/2.
* `crystal_infinitely_many_zeros`: final theorem.  EXPLICIT HYPOTHESES (nothing hidden):
    - the majorant bound ‖f n‖ ≤ g n and the summability of Σ g(n) n^(-σ) for σ > 3/2
      (for g = r_3-like this is NOT proved here; it is an explicit hypothesis);
    - the certified zero z0 (3/2 < Re z0, LSeries f z0 = 0) and the non-vanishing point w (3/2 < Re w,
      LSeries f w ≠ 0): these numbers come from Arb certificates, supplied separately, never combined here.
NOT PROVED: the relative-density version (a positive proportion of heights) needs a syndetic
return-time lemma for the almost periods; only unboundedness of Im is proved.
-/
import Mathlib
import FrustratedOptimality.LeechM4

open Complex LSeries

namespace Harmonic.InfiniteZeros

/-- Summability at every real `σ > σ1` gives analyticity of the L-series on `σ1 < Re s`. -/
theorem analytic_of_summable {f : ℕ → ℂ} {σ1 : ℝ} (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) :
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

theorem infinite_zeros_generic {f : ℕ → ℂ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0 :=
  FrustratedOptimality.M4.LSeries_zeros_unbounded (analytic_of_summable hS) hS hz0 h0 hw hw0 hε T

theorem crystal_summable {f : ℕ → ℂ} {g : ℕ → ℝ} (hfg : ∀ n, ‖f n‖ ≤ g n) (hg0 : ∀ n, 0 ≤ g n)
    (hg : ∀ σ : ℝ, 3 / 2 < σ → LSeriesSummable (fun n => (g n : ℂ)) σ) :
    ∀ σ : ℝ, 3 / 2 < σ → LSeriesSummable f σ := by
  intro σ hσ
  have h := (hg σ hσ).norm
  refine Summable.of_norm_bounded h fun n => ?_
  have := LSeries.norm_term_le (f := f) (g := fun n => (g n : ℂ)) (σ : ℂ) (n := n)
    (by simpa [abs_of_nonneg (hg0 n)] using hfg n)
  exact this

/-- Final theorem; see the header for the explicit hypotheses. -/
theorem crystal_infinitely_many_zeros {f : ℕ → ℂ} {g : ℕ → ℝ} (hfg : ∀ n, ‖f n‖ ≤ g n)
    (hg0 : ∀ n, 0 ≤ g n)
    (hg : ∀ σ : ℝ, 3 / 2 < σ → LSeriesSummable (fun n => (g n : ℂ)) σ)
    {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0 :=
  infinite_zeros_generic (crystal_summable hfg hg0 hg) hz0 h0 hw hw0 hε T

#print axioms analytic_of_summable
#print axioms infinite_zeros_generic
#print axioms crystal_summable
#print axioms crystal_infinitely_many_zeros

end Harmonic.InfiniteZeros
