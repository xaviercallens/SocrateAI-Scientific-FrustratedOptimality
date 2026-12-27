/-
Mutant 3 of Harmonic.TwoShell: replace `c.re + r` with `c.re - r` in the exponential of `hdom`
in `twoShell_zero`, keeping every hypothesis name and the entire proof body character-for-character
identical. This mutant statement is mathematically FALSE (see REPORT.md for certified counterexample).
-/
import Mathlib
import FrustratedOptimality.LeechZeroExist

open Complex Metric

namespace Harmonic.TwoShellMutant3

noncomputable def P (a b : ℂ) (l1 l2 : ℝ) (s : ℂ) : ℂ :=
  a * exp (-((l1 : ℂ) * s)) + b * exp (-((l2 : ℂ) * s))

theorem twoShell_factor {a b : ℂ} {l1 l2 : ℝ} {c : ℂ} (hc : P a b l1 l2 c = 0) (z : ℂ) :
    P a b l1 l2 z = a * exp (-((l1 : ℂ) * z)) * (1 - exp (-(((l2 - l1 : ℝ) : ℂ) * (z - c)))) := by
  have hb : b * exp (-((l2 : ℂ) * c)) = -(a * exp (-((l1 : ℂ) * c))) := by
    have := hc; unfold P at this; linear_combination this
  have e2 : exp (-((l2 : ℂ) * z)) = exp (-((l2 : ℂ) * c)) * exp (-((l2 : ℂ) * (z - c))) := by
    rw [← exp_add]; congr 1; ring
  have e1 : exp (-((l1 : ℂ) * z)) * exp (-(((l2 - l1 : ℝ) : ℂ) * (z - c)))
      = exp (-((l1 : ℂ) * c)) * exp (-((l2 : ℂ) * (z - c))) := by
    rw [← exp_add, ← exp_add]; congr 1; push_cast; ring
  unfold P
  linear_combination b * e2 + a * e1 + exp (-((l2 : ℂ) * (z - c))) * hb

theorem twoShell_norm_lower {a b : ℂ} {l1 l2 : ℝ} (h1 : 0 ≤ l1) (hl : l1 < l2) {c : ℂ}
    (hc : P a b l1 l2 c = 0) {r : ℝ} (hr : 0 < r) (hwr : (l2 - l1) * r ≤ 1) {z : ℂ} (hz : z ∈ sphere c r) :
    ‖a‖ * Real.exp (-(l1 * (c.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r)) ≤ ‖P a b l1 l2 z‖ := by
  have hw : 0 < l2 - l1 := sub_pos.mpr hl
  have hzr : ‖z - c‖ = r := by simpa [dist_eq_norm] using mem_sphere.mp hz
  rw [twoShell_factor hc, norm_mul, norm_mul]
  have hre : z.re ≤ c.re + r := by
    have := (Complex.re_le_norm (z - c)); rw [hzr, Complex.sub_re] at this; linarith
  have hexp : Real.exp (-(l1 * (c.re + r))) ≤ ‖exp (-((l1 : ℂ) * z))‖ := by
    rw [Complex.norm_exp]
    apply Real.exp_le_exp.mpr
    simp only [Complex.neg_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    nlinarith
  set x : ℂ := -(((l2 - l1 : ℝ) : ℂ) * (z - c)) with hx
  have hxn : ‖x‖ = (l2 - l1) * r := by
    rw [hx, norm_neg, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hw, hzr]
  have hx1 : ‖x‖ ≤ 1 := by rw [hxn]; exact hwr
  have hsq := Complex.norm_exp_sub_one_sub_id_le hx1
  have hlow : ‖x‖ - ‖x‖ ^ 2 ≤ ‖1 - exp x‖ := by
    have h2 : ‖x‖ ≤ ‖exp x - 1‖ + ‖exp x - 1 - x‖ := by
      have := norm_sub_le (exp x - 1) (exp x - 1 - x)
      simpa using this
    rw [norm_sub_rev 1 (exp x)]
    linarith
  have hlow' : (l2 - l1) * r * (1 - (l2 - l1) * r) ≤ ‖1 - exp x‖ := by
    rw [hxn] at hlow; nlinarith
  have hnn : 0 ≤ (l2 - l1) * r * (1 - (l2 - l1) * r) := by
    apply mul_nonneg (by positivity); linarith
  calc ‖a‖ * Real.exp (-(l1 * (c.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r))
      ≤ ‖a‖ * ‖exp (-((l1 : ℂ) * z))‖ * ‖1 - exp x‖ := by
        apply mul_le_mul (mul_le_mul_of_nonneg_left hexp (norm_nonneg a)) hlow' hnn
        positivity
    _ = ‖a‖ * ‖exp (-((l1 : ℂ) * z))‖ * ‖1 - exp x‖ := rfl

/-- MUTANT 3: `c.re - r` instead of `c.re + r` in `hdom`, with identical proof. -/
theorem twoShell_zero {f : ℂ → ℂ} {a b : ℂ} {l1 l2 : ℝ} (h1 : 0 ≤ l1) (hl : l1 < l2) {c : ℂ}
    (hc : P a b l1 l2 c = 0) {r ρ : ℝ} (hr : 0 < r) (hwr : (l2 - l1) * r ≤ 1)
    (hf : DiffContOnCl ℂ f (ball c r))
    (hR : ∀ z ∈ closedBall c r, ‖f z - P a b l1 l2 z‖ ≤ ρ)
    (hdom : 2 * ρ < ‖a‖ * Real.exp (-(l1 * (c.re - r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r))) :
    ∃ z ∈ ball c r, f z = 0 := by
  refine FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere (g := P a b l1 l2) (δ := ρ) hf hr
    (hR c (mem_closedBall_self hr.le)) (fun z hz => hR z (sphere_subset_closedBall hz)) (fun z hz => ?_)
  rw [hc, norm_zero, zero_add]
  exact lt_of_lt_of_le hdom (twoShell_norm_lower h1 hl hc hr hwr hz)

end Harmonic.TwoShellMutant3
