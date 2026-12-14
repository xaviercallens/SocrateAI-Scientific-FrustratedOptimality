import Mathlib.Analysis.SpecialFunctions.Gaussian.PoissonSummation
import Mathlib.NumberTheory.ModularForms.JacobiTheta.TwoVariable

namespace TriangularPeriodic.Poisson2

open Complex Real

/-- **Shifted, twisted 1D theta transformation** (from Mathlib's `Complex.tsum_exp_neg_quadratic`). -/
theorem tsum_shift_twist {A : ℂ} (hA : 0 < A.re) (u : ℂ) (s : ℝ) :
    (∑' n : ℤ, cexp (-π * A * ((n : ℂ) + s) ^ 2 + 2 * π * I * u * ((n : ℂ) + s))) =
      1 / A ^ (1 / 2 : ℂ) * ∑' k : ℤ, cexp (-π / A * ((k : ℂ) - u) ^ 2 + 2 * π * I * k * s) := by
  have hA0 : A ≠ 0 := by intro h; simp [h] at hA
  have h := Complex.tsum_exp_neg_quadratic hA (-A * s + I * u)
  set C : ℂ := cexp (-π * A * (s : ℂ) ^ 2 + 2 * π * I * u * s) with hC
  have hL (n : ℤ) : cexp (-π * A * ((n : ℂ) + s) ^ 2 + 2 * π * I * u * ((n : ℂ) + s)) =
      C * cexp (-π * A * (n : ℂ) ^ 2 + 2 * π * (-A * s + I * u) * n) := by
    rw [hC, ← Complex.exp_add]; congr 1; ring
  have hR (k : ℤ) : cexp (-π / A * ((k : ℂ) - u) ^ 2 + 2 * π * I * k * s) =
      C * cexp (-π / A * ((k : ℂ) + I * (-A * s + I * u)) ^ 2) := by
    rw [hC, ← Complex.exp_add]; congr 1
    field_simp
    ring_nf
    rw [I_sq, I_pow_three, I_pow_four]
    ring
  simp_rw [hL, hR]
  rw [tsum_mul_left, tsum_mul_left, h]
  ring

/-- Shifted real Gaussians are summable over `ℤ` (via `summable_jacobiTheta₂_term_iff`). -/
theorem summable_gauss_shift {c : ℝ} (hc : 0 < c) (s : ℝ) :
    Summable (fun n : ℤ => rexp (-c * ((n : ℝ) + s) ^ 2)) := by
  have h := ((summable_jacobiTheta₂_term_iff (I * ((c * s / π : ℝ) : ℂ)) (I * ((c / π : ℝ) : ℂ))).mpr
    (by simp; positivity)).norm
  refine (h.mul_left (rexp (-c * s ^ 2))).congr (fun n => ?_)
  rw [norm_jacobiTheta₂_term, ← Real.exp_add]
  congr 1
  simp only [mul_im, I_re, I_im, ofReal_re, ofReal_im, zero_mul, one_mul, zero_add]
  field_simp
  ring

/-- Summability on `ℤ × ℤ` from a product of shifted Gaussian bounds. -/
theorem summable_of_norm_le_gauss {f : ℤ × ℤ → ℂ} {c₁ c₂ : ℝ} (hc₁ : 0 < c₁) (hc₂ : 0 < c₂) (s₁ s₂ : ℝ)
    (h : ∀ p : ℤ × ℤ, ‖f p‖ ≤ rexp (-c₁ * ((p.1 : ℝ) + s₁) ^ 2) * rexp (-c₂ * ((p.2 : ℝ) + s₂) ^ 2)) :
    Summable f :=
  Summable.of_norm (((summable_gauss_shift hc₁ s₁).mul_of_nonneg (summable_gauss_shift hc₂ s₂)
    (fun _ => (Real.exp_pos _).le) (fun _ => (Real.exp_pos _).le)).of_nonneg_of_le
    (fun _ => norm_nonneg _) h)

/-- The real binary quadratic form `a x² + 2 b x y + d y²`. -/
def qf (a b d x y : ℝ) : ℝ := a * x ^ 2 + 2 * b * x * y + d * y ^ 2

/-- Coercivity of a positive definite binary form: `(det / trace) (x² + y²) ≤ Q(x, y)`, from the identity
`(a + d) Q(x,y) - (ad - b²)(x² + y²) = (a x + b y)² + (b x + d y)²`. -/
theorem qf_ge {a b d : ℝ} (ha : 0 < a) (hD : 0 < a * d - b ^ 2) (x y : ℝ) :
    (a * d - b ^ 2) / (a + d) * (x ^ 2 + y ^ 2) ≤ qf a b d x y := by
  have hd : 0 < d := by nlinarith [sq_nonneg b]
  rw [div_mul_eq_mul_div, div_le_iff₀ (by linarith), qf]
  nlinarith [sq_nonneg (a * x + b * y), sq_nonneg (b * x + d * y)]

theorem norm_cexp_re (w : ℂ) (r t : ℝ) : ‖cexp (w * (r : ℂ) + I * (t : ℂ))‖ = rexp (w.re * r) := by
  rw [norm_exp]; simp

/-- Summability of `exp(-π w Q(p + s) + 2π i ⟨p, t⟩)` over `ℤ²` for `Re w > 0`, `Q` positive definite. -/
theorem summable_qf {w : ℂ} (hw : 0 < w.re) {a b d : ℝ} (ha : 0 < a) (hD : 0 < a * d - b ^ 2)
    (s₁ s₂ t₁ t₂ : ℝ) :
    Summable (fun p : ℤ × ℤ => cexp (-π * w * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ) +
      2 * π * I * (((p.1 : ℝ) * t₁ + (p.2 : ℝ) * t₂ : ℝ) : ℂ))) := by
  have hd : 0 < d := by nlinarith [sq_nonneg b]
  set c : ℝ := π * w.re * ((a * d - b ^ 2) / (a + d)) with hc
  have hc0 : 0 < c := by have := Real.pi_pos; positivity
  refine summable_of_norm_le_gauss hc0 hc0 s₁ s₂ (fun p => ?_)
  have he : -π * w * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ) +
      2 * π * I * (((p.1 : ℝ) * t₁ + (p.2 : ℝ) * t₂ : ℝ) : ℂ) =
      (-π * w) * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ) +
        I * ((2 * π * ((p.1 : ℝ) * t₁ + (p.2 : ℝ) * t₂) : ℝ) : ℂ) := by push_cast; ring
  rw [he, norm_cexp_re, ← Real.exp_add]
  apply Real.exp_le_exp.mpr
  have hq := qf_ge ha hD ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂)
  have hre : (-(π : ℂ) * w).re = -π * w.re := by simp
  rw [hre]
  have hpw : 0 < π * w.re := by have := Real.pi_pos; positivity
  nlinarith [mul_le_mul_of_nonneg_left hq hpw.le]

theorem re_inv_pos {w : ℂ} (hw : 0 < w.re) : 0 < (w⁻¹).re := by
  rw [inv_re]
  exact div_pos hw (normSq_pos.mpr (by intro h; simp [h] at hw))

/-- **R2: rank-2 Gaussian theta transformation, complex parameter.** For `Re z > 0`, a positive definite real form
`Q = qf a b d` (`a > 0`, `D = ad - b² > 0`) and a real shift `s`,
`Σ_{p ∈ ℤ²} exp(-π z Q(p + s)) = (z d)^{-1/2} (z D / d)^{-1/2} Σ_{p ∈ ℤ²} exp(-π (z D)^{-1} Q*(p)) e^{2π i ⟨p, s⟩}`,
where `Q* = qf d (-b) a` (so `Q*/D = Q⁻¹`). Proof: 1D transformation in the second coordinate, Fubini, 1D
transformation in the first coordinate. -/
theorem poisson2_gauss {z : ℂ} (hz : 0 < z.re) {a b d : ℝ} (ha : 0 < a) (hD : 0 < a * d - b ^ 2)
    (s₁ s₂ : ℝ) :
    ∑' p : ℤ × ℤ, cexp (-π * z * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ)) =
      1 / (z * d) ^ (1 / 2 : ℂ) * (1 / (z * (((a * d - b ^ 2) / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ)) *
        ∑' p : ℤ × ℤ, cexp (-π / (z * ((a * d - b ^ 2 : ℝ) : ℂ)) * (qf d (-b) a p.1 p.2 : ℂ) +
          2 * π * I * (((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂ : ℝ) : ℂ)) := by
  have hd : 0 < d := by nlinarith [sq_nonneg b]
  set D : ℝ := a * d - b ^ 2 with hDdef
  have hz0 : z ≠ 0 := by intro h; simp [h] at hz
  have hd0 : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hD0 : (D : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  have hzd : 0 < (z * (d : ℂ)).re := by simp; positivity
  have hDd : 0 < D / d := div_pos hD hd
  have hzD : 0 < (z * ((D / d : ℝ) : ℂ)).re := by
    rw [mul_comm, re_ofReal_mul]; positivity
  -- summability of the left side
  have hF : Summable (fun p : ℤ × ℤ => cexp (-π * z * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ))) :=
    (summable_qf hz ha hD s₁ s₂ 0 0).congr (fun p => by simp)
  -- the middle function
  let G : ℤ → ℤ → ℂ := fun m k =>
    cexp (-π * (z * ((D / d : ℝ) : ℂ)) * ((m : ℂ) + s₁) ^ 2 + 2 * π * I * ((k : ℂ) * b / d) * ((m : ℂ) + s₁)) *
      cexp (-π / (z * d) * (k : ℂ) ^ 2 + 2 * π * I * k * s₂)
  have hinner (m : ℤ) : ∑' n : ℤ, cexp (-π * z * (qf a b d ((m : ℝ) + s₁) ((n : ℝ) + s₂) : ℂ)) =
      1 / (z * d) ^ (1 / 2 : ℂ) * ∑' k : ℤ, G m k := by
    have h1 (n : ℤ) : cexp (-π * z * (qf a b d ((m : ℝ) + s₁) ((n : ℝ) + s₂) : ℂ)) =
        cexp (-π * (z * d) * ((n : ℂ) + s₂) ^ 2 + 2 * π * I * (I * z * b * ((m : ℂ) + s₁)) * ((n : ℂ) + s₂)) *
          cexp (-π * z * a * ((m : ℂ) + s₁) ^ 2) := by
      rw [← Complex.exp_add]; congr 1; simp only [qf]; push_cast; ring_nf; rw [I_sq]; ring
    simp_rw [h1]
    rw [tsum_mul_right, tsum_shift_twist hzd, mul_assoc, ← tsum_mul_right]
    congr 1
    apply tsum_congr
    intro k
    simp only [G]
    rw [← Complex.exp_add, ← Complex.exp_add]
    congr 1
    rw [hDdef]
    push_cast
    field_simp
    ring_nf
    try simp only [I_sq]
    ring
  have hG : Summable (Function.uncurry G) := by
    have hc₁ : 0 < π * z.re * (D / d) := by have := Real.pi_pos; positivity
    have hc₂ : 0 < π * ((z * d)⁻¹).re := mul_pos Real.pi_pos (re_inv_pos hzd)
    refine summable_of_norm_le_gauss hc₁ hc₂ s₁ 0 (fun p => le_of_eq ?_)
    simp only [Function.uncurry, G, norm_mul]
    have e1 : -π * (z * ((D / d : ℝ) : ℂ)) * ((p.1 : ℂ) + s₁) ^ 2 +
        2 * π * I * ((p.2 : ℂ) * b / d) * ((p.1 : ℂ) + s₁) =
        (-π * (z * ((D / d : ℝ) : ℂ))) * ((((p.1 : ℝ) + s₁) ^ 2 : ℝ) : ℂ) +
          I * ((2 * π * ((p.2 : ℝ) * b / d) * ((p.1 : ℝ) + s₁) : ℝ) : ℂ) := by push_cast; ring
    have e2 : -π / (z * d) * (p.2 : ℂ) ^ 2 + 2 * π * I * p.2 * s₂ =
        (-π * (z * d)⁻¹) * ((((p.2 : ℝ) + 0) ^ 2 : ℝ) : ℂ) + I * ((2 * π * p.2 * s₂ : ℝ) : ℂ) := by
      push_cast; ring
    rw [e1, e2, norm_cexp_re, norm_cexp_re]
    congr 2 <;> simp only [mul_re, neg_re, neg_im, ofReal_re, ofReal_im, sub_zero, mul_zero] <;> ring
  -- the dual function
  let H : ℤ → ℤ → ℂ := fun j k => cexp (-π / (z * (D : ℂ)) * (qf d (-b) a j k : ℂ) +
    2 * π * I * (((j : ℝ) * s₁ + (k : ℝ) * s₂ : ℝ) : ℂ))
  have hstep (k : ℤ) : ∑' m : ℤ, G m k = 1 / (z * ((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ) * ∑' j : ℤ, H j k := by
    simp only [G]
    rw [tsum_mul_right, tsum_shift_twist hzD, mul_assoc, ← tsum_mul_right]
    congr 1
    apply tsum_congr
    intro j
    simp only [H]
    rw [← Complex.exp_add]
    congr 1
    simp only [qf, hDdef]
    have hD1 : ((d : ℂ) * a - b ^ 2) ≠ 0 := by
      rw [show ((d : ℂ) * a - b ^ 2) = ((a * d - b ^ 2 : ℝ) : ℂ) by push_cast; ring]; exact hD0
    have hD2 : ((a : ℂ) * d - b ^ 2) ≠ 0 := by
      rw [show ((a : ℂ) * d - b ^ 2) = ((a * d - b ^ 2 : ℝ) : ℂ) by push_cast; ring]; exact hD0
    push_cast
    field_simp
    ring_nf
  have hH : Summable (Function.uncurry H) := by
    have hw : 0 < ((z * (D : ℂ))⁻¹).re := re_inv_pos (by rw [mul_comm, re_ofReal_mul]; positivity)
    refine (summable_qf hw hd (show 0 < d * a - (-b) ^ 2 by nlinarith) 0 0 s₁ s₂).congr (fun p => ?_)
    simp only [Function.uncurry, H, add_zero]
    congr 1
  rw [hF.tsum_prod]
  simp_rw [hinner]
  rw [tsum_mul_left, ← hG.tsum_comm]
  simp_rw [hstep]
  rw [tsum_mul_left, hH.tsum_comm,
    show (∑' (j : ℤ) (k : ℤ), H j k) = ∑' p : ℤ × ℤ, Function.uncurry H p from hH.tsum_prod.symm]
  simp only [Function.uncurry, H]
  ring



/-! ### Controls for `poisson2_gauss` (identity form `Q = x² + y²`, `s = 0`, `z = t` real)

Positive control: the instance of `poisson2_gauss` is `T t = (1/t) T (1/t)` and agrees with the square of Mathlib's 1D
statement `Real.tsum_exp_neg_mul_int_sq`. Negative control: the normalisation factor is essential, i.e. the same
statement with the factor `1/t` removed is false (`T 4 ≠ T (1/4)`). -/

/-- The rank-2 Gaussian sum for the identity form. -/
noncomputable def T2 (t : ℝ) : ℂ := ∑' p : ℤ × ℤ, cexp (-π * (t : ℂ) * (((p.1 : ℝ) ^ 2 + (p.2 : ℝ) ^ 2 : ℝ) : ℂ))

/-- The 1D Gaussian sum. -/
noncomputable def S1 (t : ℝ) : ℝ := ∑' n : ℤ, rexp (-π * t * (n : ℝ) ^ 2)

theorem S1_pos {t : ℝ} (ht : 0 < t) : 0 < S1 t := by
  have hs : Summable (fun n : ℤ => rexp (-π * t * (n : ℝ) ^ 2)) := by
    have := summable_gauss_shift (c := π * t) (by positivity) 0
    refine this.congr (fun n => ?_)
    simp
  have h0 := hs.le_tsum 0 (fun j _ => (Real.exp_pos _).le)
  have : (1 : ℝ) ≤ S1 t := by simpa [S1] using h0
  linarith

/-- Rank-2 sum is the square of the 1D sum (Fubini / product of absolutely summable series). -/
theorem T2_eq_sq {t : ℝ} (ht : 0 < t) : T2 t = ((S1 t : ℝ) : ℂ) ^ 2 := by
  have hs : Summable (fun n : ℤ => rexp (-π * t * (n : ℝ) ^ 2)) := by
    have := summable_gauss_shift (c := π * t) (by positivity) 0
    exact this.congr (fun n => by simp)
  have hsC : Summable (fun n : ℤ => ‖cexp (-π * (t : ℂ) * (n : ℂ) ^ 2)‖) := by
    refine hs.congr (fun n => ?_)
    rw [norm_exp]; congr 1; simp [sq]
  have hS : ((S1 t : ℝ) : ℂ) = ∑' n : ℤ, cexp (-π * (t : ℂ) * (n : ℂ) ^ 2) := by
    simp only [S1]
    rw [Complex.ofReal_tsum]; apply tsum_congr; intro n; push_cast; rfl
  rw [hS, sq, tsum_mul_tsum_of_summable_norm hsC hsC]
  unfold T2
  apply tsum_congr; intro p
  rw [← Complex.exp_add]; congr 1; push_cast; ring


/-- The instance of `poisson2_gauss` at `Q = x² + y²`, `s = 0`, `z = t`. -/
theorem T2_inversion {t : ℝ} (ht : 0 < t) : T2 t = (1 / (t : ℂ)) * T2 (1 / t) := by
  have h := poisson2_gauss (z := (t : ℂ)) (by simpa using ht) (a := 1) (b := 0) (d := 1) one_pos
    (by norm_num) 0 0
  have ht0 : (t : ℂ) ≠ 0 := by exact_mod_cast ht.ne'
  have hc : ((t : ℂ) * 1) ^ (1 / 2 : ℂ) * ((t : ℂ) * 1) ^ (1 / 2 : ℂ) = t := by
    rw [← Complex.cpow_add _ _ (by simpa using ht0)]
    norm_num
  have e3 : (1 / ((t : ℂ) * ((1 : ℝ) : ℂ)) ^ (1 / 2 : ℂ)) *
      (1 / ((t : ℂ) * (((1 * 1 - 0 ^ 2) / 1 : ℝ) : ℂ)) ^ (1 / 2 : ℂ)) = 1 / (t : ℂ) := by
    have : ((t : ℂ) * (((1 * 1 - 0 ^ 2) / 1 : ℝ) : ℂ)) = (t : ℂ) * ((1 : ℝ) : ℂ) := by norm_num
    have h1 : ((t : ℂ) * ((1 : ℝ) : ℂ)) = (t : ℂ) * 1 := by norm_num
    rw [this, h1, one_div_mul_one_div, hc]
  unfold T2
  refine (tsum_congr (fun p => ?_)).trans (h.trans ?_)
  · simp only [qf]; push_cast; ring_nf
  · rw [e3]
    congr 1
    apply tsum_congr; intro p
    simp only [qf]; push_cast; ring_nf

/-- Positive control: the same identity from Mathlib's 1D statement (`Real.tsum_exp_neg_mul_int_sq`) squared. -/
theorem T2_inversion_1D {t : ℝ} (ht : 0 < t) : T2 t = (1 / (t : ℂ)) * T2 (1 / t) := by
  have h1 := Real.tsum_exp_neg_mul_int_sq ht
  have hS : S1 t = 1 / t ^ (1 / 2 : ℝ) * S1 (1 / t) := by
    simp only [S1]; rw [h1]; congr 3; ext n; congr 1; ring
  rw [T2_eq_sq ht, T2_eq_sq (by positivity), hS]
  have hsq : (t ^ (1 / 2 : ℝ)) ^ 2 = t := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul ht.le]; norm_num
  have hp : (t ^ (1 / 2 : ℝ)) ≠ 0 := (Real.rpow_pos_of_pos ht _).ne'
  push_cast
  have : ((t ^ (1 / 2 : ℝ) : ℝ) : ℂ) ^ 2 = t := by exact_mod_cast hsq
  have hp' : ((t ^ (1 / 2 : ℝ) : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hp
  field_simp
  rw [this]
  have ht0 : (t : ℂ) ≠ 0 := by exact_mod_cast ht.ne'
  exact (mul_div_cancel_left₀ _ ht0).symm

/-- Negative control: dropping the normalisation factor `1/t` gives a false statement (`T2 4 ≠ T2 (1/4)`). -/
theorem T2_inversion_without_factor_false : T2 4 ≠ T2 (1 / 4) := by
  intro h
  have h4 := T2_inversion (t := 4) (by norm_num)
  rw [← h] at h4
  have hpos : T2 4 ≠ 0 := by
    rw [T2_eq_sq (by norm_num)]
    have := S1_pos (t := 4) (by norm_num)
    exact pow_ne_zero 2 (by exact_mod_cast this.ne')
  apply hpos
  have : (T2 4) * (1 - 1 / (4 : ℂ)) = 0 := by
    push_cast at h4 ⊢; linear_combination h4
  have h34 : (1 - 1 / (4 : ℂ)) ≠ 0 := by norm_num
  exact (mul_eq_zero.mp this).resolve_right h34

end TriangularPeriodic.Poisson2

#print axioms TriangularPeriodic.Poisson2.tsum_shift_twist
#print axioms TriangularPeriodic.Poisson2.summable_qf
#print axioms TriangularPeriodic.Poisson2.poisson2_gauss
#print axioms TriangularPeriodic.Poisson2.T2_inversion
#print axioms TriangularPeriodic.Poisson2.T2_inversion_1D
#print axioms TriangularPeriodic.Poisson2.T2_inversion_without_factor_false
