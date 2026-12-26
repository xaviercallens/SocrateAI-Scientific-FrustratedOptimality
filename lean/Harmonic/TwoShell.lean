/-
Harmonic.TwoShell — when two shells dominate, the zeros exist and sit on the beat lattice.
SocrateAI Lab, 27 Dec 2026.  Producer: Claude (written with AI assistance).  PROPOSED, not independently
verified; no tier set.  Nothing here is claimed to be new mathematics: it is the minimum-modulus form of Rouché's
argument for a dominant binomial.

Setting: a function `f` (think of a lattice sum `∑ q_v ‖v‖^(-2s)`, a general Dirichlet series) and its two-shell part
`P s = a * exp (-(l1 * s)) + b * exp (-(l2 * s))` with real exponents `0 ≤ l1 < l2` (`l = log ‖v‖²`).

* `twoShell_beat`       : if `P c = 0` then `P (c + 2πk/(l2 - l1) · I) = 0` for every integer `k` (the beat lattice).
* `twoShell_norm_lower` : if `P c = 0`, `‖z - c‖ = r` and `(l2 - l1) r ≤ 1`, then
                          `‖a‖ exp(-l1 (c.re + r)) · (l2-l1) r (1 - (l2-l1) r) ≤ ‖P z‖`.
* `twoShell_zero`       : if moreover `f` is differentiable on the closed disc and `‖f - P‖ ≤ ρ` there with
                          `2ρ < ‖a‖ exp(-l1 (c.re + r)) (l2-l1) r (1 - (l2-l1) r)`, then `f` has a zero in the open disc.
* `twoShell_zeros_on_beat_lattice` : under the same bound on the half-plane `c.re - r ≤ Re z`, `f` has a zero within
                          `r` of EVERY beat point `c + 2πk/(l2-l1) · I`, `k ∈ ℤ`.

EXPLICIT HYPOTHESES (nothing hidden): the remainder bound `‖f z - P z‖ ≤ ρ` and differentiability of `f` are
assumptions; for a concrete lattice they come from a tail estimate supplied separately (not proved here).
* `balance_near_exponent` : for weights with `c n^α ≤ a ≤ C n^α`, every pair of shells balances at a height within
                          `log (C/c) / log (n₂/n₁)` of `α` (real arithmetic only; explains why the hypothesis above fails
                          for series with regularly growing coefficients).
NOT PROVED: uniqueness of the zero in each disc; absence of zeros outside the discs.
-/
import Mathlib
import FrustratedOptimality.LeechZeroExist

open Complex Metric

namespace Harmonic.TwoShell

/-- The two-shell part. -/
noncomputable def P (a b : ℂ) (l1 l2 : ℝ) (s : ℂ) : ℂ :=
  a * exp (-((l1 : ℂ) * s)) + b * exp (-((l2 : ℂ) * s))

/-- Factorisation around a zero `c` of `P`. -/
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

/-- The beat lattice: translating a zero of `P` by `2πk/(l2 - l1)` along the imaginary axis gives a zero. -/
theorem twoShell_beat {a b : ℂ} {l1 l2 : ℝ} (hl : l1 < l2) {c : ℂ} (hc : P a b l1 l2 c = 0) (k : ℤ) :
    P a b l1 l2 (c + ((2 * Real.pi * k / (l2 - l1) : ℝ) : ℂ) * I) = 0 := by
  have hw : (l2 - l1) ≠ 0 := (sub_pos.mpr hl).ne'
  have hR : (l2 - l1) * (2 * Real.pi * k / (l2 - l1)) = 2 * Real.pi * k := by field_simp
  have h : ((l2 - l1 : ℝ) : ℂ) * ((2 * Real.pi * k / (l2 - l1) : ℝ) : ℂ) = 2 * Real.pi * k := by
    rw [← Complex.ofReal_mul, hR]; push_cast; ring
  rw [twoShell_factor hc]
  have : exp (-(((l2 - l1 : ℝ) : ℂ) * (c + ((2 * Real.pi * k / (l2 - l1) : ℝ) : ℂ) * I - c))) = 1 := by
    rw [exp_eq_one_iff]
    refine ⟨-k, ?_⟩
    rw [Int.cast_neg]
    linear_combination (-I) * h
  rw [this]; ring

/-- Lower bound of `‖P‖` on a circle around one of its zeros. -/
theorem twoShell_norm_lower {a b : ℂ} {l1 l2 : ℝ} (h1 : 0 ≤ l1) (hl : l1 < l2) {c : ℂ}
    (hc : P a b l1 l2 c = 0) {r : ℝ} (hr : 0 < r) (hwr : (l2 - l1) * r ≤ 1) {z : ℂ} (hz : z ∈ sphere c r) :
    ‖a‖ * Real.exp (-(l1 * (c.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r)) ≤ ‖P a b l1 l2 z‖ := by
  have hw : 0 < l2 - l1 := sub_pos.mpr hl
  have hzr : ‖z - c‖ = r := by simpa [dist_eq_norm] using mem_sphere.mp hz
  rw [twoShell_factor hc, norm_mul, norm_mul]
  -- first factor
  have hre : z.re ≤ c.re + r := by
    have := (Complex.re_le_norm (z - c)); rw [hzr, Complex.sub_re] at this; linarith
  have hexp : Real.exp (-(l1 * (c.re + r))) ≤ ‖exp (-((l1 : ℂ) * z))‖ := by
    rw [Complex.norm_exp]
    apply Real.exp_le_exp.mpr
    simp only [Complex.neg_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    nlinarith
  -- second factor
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

/-- **Existence.** If the remainder `f - P` is at most `ρ` on the closed disc around a zero `c` of `P`
and `2ρ` is below the lower bound of `‖P‖` on the circle, then `f` has a zero in the open disc. -/
theorem twoShell_zero {f : ℂ → ℂ} {a b : ℂ} {l1 l2 : ℝ} (h1 : 0 ≤ l1) (hl : l1 < l2) {c : ℂ}
    (hc : P a b l1 l2 c = 0) {r ρ : ℝ} (hr : 0 < r) (hwr : (l2 - l1) * r ≤ 1)
    (hf : DiffContOnCl ℂ f (ball c r))
    (hR : ∀ z ∈ closedBall c r, ‖f z - P a b l1 l2 z‖ ≤ ρ)
    (hdom : 2 * ρ < ‖a‖ * Real.exp (-(l1 * (c.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r))) :
    ∃ z ∈ ball c r, f z = 0 := by
  refine FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere (g := P a b l1 l2) (δ := ρ) hf hr
    (hR c (mem_closedBall_self hr.le)) (fun z hz => hR z (sphere_subset_closedBall hz)) (fun z hz => ?_)
  rw [hc, norm_zero, zero_add]
  exact lt_of_lt_of_le hdom (twoShell_norm_lower h1 hl hc hr hwr hz)

/-- **Zeros on the beat lattice.** With the remainder bound on the half-plane `c.re - r ≤ Re z`,
`f` has a zero within `r` of every beat point `c + 2πk/(l2 - l1)·I`. -/
theorem twoShell_zeros_on_beat_lattice {f : ℂ → ℂ} {a b : ℂ} {l1 l2 : ℝ} (h1 : 0 ≤ l1) (hl : l1 < l2)
    {c : ℂ} (hc : P a b l1 l2 c = 0) {r ρ : ℝ} (hr : 0 < r) (hwr : (l2 - l1) * r ≤ 1)
    (hfd : ∀ z : ℂ, c.re - r ≤ z.re → DifferentiableAt ℂ f z)
    (hR : ∀ z : ℂ, c.re - r ≤ z.re → ‖f z - P a b l1 l2 z‖ ≤ ρ)
    (hdom : 2 * ρ < ‖a‖ * Real.exp (-(l1 * (c.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r)))
    (k : ℤ) :
    ∃ z ∈ ball (c + ((2 * Real.pi * k / (l2 - l1) : ℝ) : ℂ) * I) r, f z = 0 := by
  set ck : ℂ := c + ((2 * Real.pi * k / (l2 - l1) : ℝ) : ℂ) * I with hck
  have hre : ck.re = c.re := by
    rw [hck]
    simp only [Complex.add_re, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, Complex.I_re,
      Complex.I_im]
    ring
  have hin : ∀ z ∈ closedBall ck r, c.re - r ≤ z.re := by
    intro z hz
    have h := (Complex.abs_re_le_norm (z - ck)).trans (dist_eq_norm z ck ▸ mem_closedBall.mp hz)
    rw [Complex.sub_re, hre] at h
    linarith [(abs_le.mp h).1]
  have hf : DiffContOnCl ℂ f (ball ck r) := by
    refine DifferentiableOn.diffContOnCl fun z hz => ?_
    rw [closure_ball ck hr.ne'] at hz
    exact (hfd z (hin z hz)).differentiableWithinAt
  have hdom' : 2 * ρ < ‖a‖ * Real.exp (-(l1 * (ck.re + r))) * ((l2 - l1) * r * (1 - (l2 - l1) * r)) := by
    rw [hre]; exact hdom
  exact twoShell_zero h1 hl (twoShell_beat hl hc k) hr hwr hf (fun z hz => hR z (hin z hz)) hdom'

/-- **Why two shells never dominate a regular series.** If the shell weights satisfy
`c n^α ≤ a ≤ C n^α`, the height `log (a₂/a₁) / log (n₂/n₁)` at which two shells balance is within
`log (C/c) / log (n₂/n₁)` of `α`, whatever the two shells: all pairs balance near the same height. -/
theorem balance_near_exponent {a1 a2 c C α n1 n2 : ℝ} (hc : 0 < c) (hn1 : 0 < n1) (h12 : n1 < n2)
    (h1l : c * n1 ^ α ≤ a1) (h1u : a1 ≤ C * n1 ^ α) (h2l : c * n2 ^ α ≤ a2) (h2u : a2 ≤ C * n2 ^ α) :
    |Real.log (a2 / a1) / Real.log (n2 / n1) - α| ≤ Real.log (C / c) / Real.log (n2 / n1) := by
  have hn2 : 0 < n2 := hn1.trans h12
  have hp1 : 0 < n1 ^ α := Real.rpow_pos_of_pos hn1 α
  have hp2 : 0 < n2 ^ α := Real.rpow_pos_of_pos hn2 α
  have ha1 : 0 < a1 := lt_of_lt_of_le (mul_pos hc hp1) h1l
  have ha2 : 0 < a2 := lt_of_lt_of_le (mul_pos hc hp2) h2l
  have hC : 0 < C := lt_of_lt_of_le hc (le_of_mul_le_mul_right (h1l.trans h1u) hp1)
  have hL : 0 < Real.log (n2 / n1) := Real.log_pos (by rw [one_lt_div hn1]; exact h12)
  have hLe : Real.log (n2 / n1) = Real.log n2 - Real.log n1 := Real.log_div hn2.ne' hn1.ne'
  have hq : Real.log (a2 / a1) = Real.log a2 - Real.log a1 := Real.log_div ha2.ne' ha1.ne'
  have hCc : Real.log (C / c) = Real.log C - Real.log c := Real.log_div hC.ne' hc.ne'
  have l1l : Real.log c + α * Real.log n1 ≤ Real.log a1 := by
    have := Real.log_le_log (mul_pos hc hp1) h1l
    rwa [Real.log_mul hc.ne' hp1.ne', Real.log_rpow hn1] at this
  have l1u : Real.log a1 ≤ Real.log C + α * Real.log n1 := by
    have := Real.log_le_log ha1 h1u
    rwa [Real.log_mul hC.ne' hp1.ne', Real.log_rpow hn1] at this
  have l2l : Real.log c + α * Real.log n2 ≤ Real.log a2 := by
    have := Real.log_le_log (mul_pos hc hp2) h2l
    rwa [Real.log_mul hc.ne' hp2.ne', Real.log_rpow hn2] at this
  have l2u : Real.log a2 ≤ Real.log C + α * Real.log n2 := by
    have := Real.log_le_log ha2 h2u
    rwa [Real.log_mul hC.ne' hp2.ne', Real.log_rpow hn2] at this
  have key : |Real.log (a2 / a1) - α * Real.log (n2 / n1)| ≤ Real.log (C / c) := by
    rw [abs_le, hq, hCc, hLe]
    constructor <;> linarith
  have hdiv : Real.log (a2 / a1) / Real.log (n2 / n1) - α
      = (Real.log (a2 / a1) - α * Real.log (n2 / n1)) / Real.log (n2 / n1) := by
    field_simp
  rw [hdiv, abs_div, abs_of_pos hL]
  gcongr

#print axioms balance_near_exponent
#print axioms twoShell_factor
#print axioms twoShell_beat
#print axioms twoShell_norm_lower
#print axioms twoShell_zero
#print axioms twoShell_zeros_on_beat_lattice

end Harmonic.TwoShell
