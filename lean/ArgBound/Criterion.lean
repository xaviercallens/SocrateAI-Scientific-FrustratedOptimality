/-
ArgBound.Criterion — T2 of the Lean tool "zero-free half-planes for combinations of Euler products".
Built on ArgBound.OnePrime (T1) and ArgCriterion (experiments/F18_beyond_lattices/lean, abstract criteria).

  * `abs_im_log_one_sub_le_arcsin_norm`: |Im Log(1 - u)| <= arcsin ‖u‖ for ‖u‖ < 1 (no unit-modulus hypothesis).
  * `abs_im_sum_log_le`: a local factor with d roots, each of modulus <= x < 1: |Im Σ_j Log(1 - u_j)| <= d arcsin x.
  * `ne_zero_of_euler_ratio`: if F = c (1 + exp Λ), Λ = Σ_i (Log(1 - a_i) - Log(1 - b_i)) and
    Σ_i (arcsin ‖a_i‖ + arcsin ‖b_i‖) < π, then F ≠ 0.
What this file does NOT contain: that a given Dirichlet series equals c (1 + exp Λ) (Euler products, Mathlib's
`EulerProduct`), the bound on the primes tail (T3), any numerical certificate (T4). The statement of the final
theorem takes the Euler-product identity as a hypothesis on Λ only through `hg : Summable ...`; the identity
"F = c * (1 + exp Λ)" is the definition of F in the conclusion, so nothing is assumed about zeta functions.
-/
import Mathlib
import ArgBound.OnePrime
import ArgCriterion

namespace ArgBound
open Complex

theorem abs_im_log_one_sub_le_arcsin_norm (u : ℂ) (hu : ‖u‖ < 1) :
    |(Complex.log (1 - u)).im| ≤ Real.arcsin ‖u‖ := by
  by_cases h0 : u = 0
  · simp [h0]
  · have hx : 0 < ‖u‖ := norm_pos_iff.mpr h0
    have hxc : ((‖u‖ : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hx.ne'
    have hz : ‖u / ((‖u‖ : ℝ) : ℂ)‖ = 1 := by
      rw [norm_div, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hx]
      exact div_self hx.ne'
    have h := abs_im_log_one_sub_le_arcsin ‖u‖ hx.le hu (u / ((‖u‖ : ℝ) : ℂ)) hz
    have e : ((‖u‖ : ℝ) : ℂ) * (u / ((‖u‖ : ℝ) : ℂ)) = u := by field_simp
    rwa [e] at h

/-- A local factor of degree d (d roots of modulus at most x < 1). -/
theorem abs_im_sum_log_le {κ : Type*} (S : Finset κ) (u : κ → ℂ) (x : ℝ) (hx : x < 1)
    (hu : ∀ j ∈ S, ‖u j‖ ≤ x) :
    |(∑ j ∈ S, Complex.log (1 - u j)).im| ≤ S.card * Real.arcsin x := by
  rw [Complex.im_sum]
  calc |∑ j ∈ S, (Complex.log (1 - u j)).im| ≤ ∑ j ∈ S, |(Complex.log (1 - u j)).im| :=
        Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ j ∈ S, Real.arcsin x := by
        apply Finset.sum_le_sum
        intro j hj
        exact (abs_im_log_one_sub_le_arcsin_norm (u j) (lt_of_le_of_lt (hu j hj) hx)).trans
          (Real.arcsin_le_arcsin (hu j hj))
    _ = S.card * Real.arcsin x := by simp

/-- Assembly: the zero-free criterion for a ratio of two Euler-type products. -/
theorem ne_zero_of_euler_ratio {ι : Type*} {c : ℂ} (hc : c ≠ 0) (a b : ι → ℂ)
    (ha : ∀ i, ‖a i‖ < 1) (hb : ∀ i, ‖b i‖ < 1)
    (hg : Summable fun i => Complex.log (1 - a i) - Complex.log (1 - b i))
    (hS : Summable fun i => Real.arcsin ‖a i‖ + Real.arcsin ‖b i‖)
    (hlt : ∑' i, (Real.arcsin ‖a i‖ + Real.arcsin ‖b i‖) < Real.pi) :
    c * (1 + Complex.exp (∑' i, (Complex.log (1 - a i) - Complex.log (1 - b i)))) ≠ 0 := by
  refine ArgCriterion.ne_zero_of_termwise_bound hc _ _ hg hS (fun i => ?_) hlt
  rw [Complex.sub_im]
  exact (abs_sub _ _).trans (add_le_add (abs_im_log_one_sub_le_arcsin_norm _ (ha i))
    (abs_im_log_one_sub_le_arcsin_norm _ (hb i)))

end ArgBound

#print axioms ArgBound.abs_im_log_one_sub_le_arcsin_norm
#print axioms ArgBound.abs_im_sum_log_le
#print axioms ArgBound.ne_zero_of_euler_ratio
