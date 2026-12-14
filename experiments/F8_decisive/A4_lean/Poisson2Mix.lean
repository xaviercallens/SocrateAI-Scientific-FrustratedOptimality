import Triangular.Poisson2

/-!
# A4 follow-up: Gaussian-mixture route to periodic Poisson; non-identity-form controls

Part 1 (`diag` section): control for `poisson2_gauss` away from the identity form, `Q = a x² + d y²`, `b = 0`,
`a ≠ d`: the instance of `poisson2_gauss` is compared with the product of two 1D transformations
(Mathlib `Real.tsum_exp_neg_mul_int_sq`), with a negative control (factor dropped).

Part 2 (`mix` section): the shifted rank-2 Gaussian transformation holds in the Banach space `C(X, ℂ)` of continuous
parameter families `t ↦ u(t) exp(-π z(t) Q(p + s))` (`X` compact, `Re z ≥ δ > 0`), hence after any continuous linear
functional (this is how upstream's `f_α` is a "Gaussian superposition": a continuous linear functional of Gaussian
atoms with complex parameter). No Fubini beyond `ContinuousLinearMap.map_tsum`.
-/

namespace TriangularPeriodic.Poisson2

open Complex Real

section diag

/-- Rank-2 sum for the diagonal form `a m² + d n²` (real `a, d, t`). -/
noncomputable def D2 (a d t : ℝ) : ℂ :=
  ∑' p : ℤ × ℤ, cexp (-π * (t : ℂ) * ((a * (p.1 : ℝ) ^ 2 + d * (p.2 : ℝ) ^ 2 : ℝ) : ℂ))

theorem S1_summable {t : ℝ} (ht : 0 < t) : Summable (fun n : ℤ => rexp (-π * t * (n : ℝ) ^ 2)) := by
  have := summable_gauss_shift (c := π * t) (by positivity) 0
  exact this.congr (fun n => by simp)

theorem S1_cast {t : ℝ} (ht : 0 < t) :
    ((S1 t : ℝ) : ℂ) = ∑' n : ℤ, cexp (-π * (t : ℂ) * (n : ℂ) ^ 2) := by
  simp only [S1]
  rw [Complex.ofReal_tsum]; apply tsum_congr; intro n; push_cast; rfl

theorem D2_eq_prod {a d t : ℝ} (ha : 0 < a) (hd : 0 < d) (ht : 0 < t) :
    D2 a d t = ((S1 (t * a) : ℝ) : ℂ) * ((S1 (t * d) : ℝ) : ℂ) := by
  have hs (c : ℝ) (hc : 0 < c) : Summable (fun n : ℤ => ‖cexp (-π * ((t * c : ℝ) : ℂ) * (n : ℂ) ^ 2)‖) := by
    refine (S1_summable (mul_pos ht hc)).congr (fun n => ?_)
    rw [norm_exp]; congr 1; simp [sq]
  rw [S1_cast (mul_pos ht ha), S1_cast (mul_pos ht hd), tsum_mul_tsum_of_summable_norm (hs a ha) (hs d hd)]
  unfold D2
  apply tsum_congr; intro p
  rw [← Complex.exp_add]; congr 1; push_cast; ring

/-- Route (ii): the transformation of `D2` from Mathlib's 1D statement, applied twice. -/
theorem D2_inversion_1D {a d t : ℝ} (ha : 0 < a) (hd : 0 < d) (ht : 0 < t) :
    D2 a d t = (((1 / ((t * d) ^ (1 / 2 : ℝ) * (t * a) ^ (1 / 2 : ℝ)) : ℝ)) : ℂ) *
      (((S1 (1 / (t * a)) : ℝ) : ℂ) * ((S1 (1 / (t * d)) : ℝ) : ℂ)) := by
  have h1 (c : ℝ) (hc : 0 < c) : S1 c = 1 / c ^ (1 / 2 : ℝ) * S1 (1 / c) := by
    have := Real.tsum_exp_neg_mul_int_sq hc
    simp only [S1]; rw [this]; congr 3; ext n; congr 1; ring
  rw [D2_eq_prod ha hd ht, h1 (t * a) (mul_pos ht ha), h1 (t * d) (mul_pos ht hd)]
  push_cast
  ring

/-- Route (i): the same statement from `poisson2_gauss` at `Q = qf a 0 d`. -/
theorem D2_inversion {a d t : ℝ} (ha : 0 < a) (hd : 0 < d) (ht : 0 < t) :
    D2 a d t = (((1 / ((t * d) ^ (1 / 2 : ℝ) * (t * a) ^ (1 / 2 : ℝ)) : ℝ)) : ℂ) *
      (((S1 (1 / (t * a)) : ℝ) : ℂ) * ((S1 (1 / (t * d)) : ℝ) : ℂ)) := by
  have h := poisson2_gauss (z := (t : ℂ)) (by simpa using ht) (a := a) (b := 0) (d := d) ha
    (by simpa using mul_pos ha hd) 0 0
  have ht0 : (t : ℂ) ≠ 0 := by exact_mod_cast ht.ne'
  have ha0 : (a : ℂ) ≠ 0 := by exact_mod_cast ha.ne'
  have hd0 : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hdual : (∑' p : ℤ × ℤ, cexp (-π / ((t : ℂ) * (((a * d - 0 ^ 2 : ℝ)) : ℂ)) * (qf d (-0) a p.1 p.2 : ℂ) +
          2 * π * I * (((p.1 : ℝ) * 0 + (p.2 : ℝ) * 0 : ℝ) : ℂ))) =
      ((S1 (1 / (t * a)) : ℝ) : ℂ) * ((S1 (1 / (t * d)) : ℝ) : ℂ) := by
    have h2 := D2_eq_prod (a := 1 / (t * a)) (d := 1 / (t * d)) (t := 1) (by positivity) (by positivity)
      one_pos
    simp only [one_mul] at h2
    rw [← h2]
    unfold D2
    apply tsum_congr; intro p
    congr 1
    simp only [qf]; push_cast; field_simp; ring
  rw [hdual] at h
  have hL : D2 a d t = ∑' p : ℤ × ℤ, cexp (-π * (t : ℂ) *
      (qf a 0 d (((p.1 : ℤ) : ℝ) + 0) (((p.2 : ℤ) : ℝ) + 0) : ℂ)) := by
    unfold D2; apply tsum_congr; intro p; congr 1; simp only [qf]; push_cast; ring
  rw [hL, h]
  congr 1
  have hta : ((t * a : ℝ) : ℂ) ^ (1 / 2 : ℂ) = (((t * a) ^ (1 / 2 : ℝ) : ℝ) : ℂ) := by
    rw [Complex.ofReal_cpow (mul_pos ht ha).le]; norm_num
  have htd : ((t * d : ℝ) : ℂ) ^ (1 / 2 : ℂ) = (((t * d) ^ (1 / 2 : ℝ) : ℝ) : ℂ) := by
    rw [Complex.ofReal_cpow (mul_pos ht hd).le]; norm_num
  have e1 : ((t : ℂ) * (d : ℂ)) = ((t * d : ℝ) : ℂ) := by push_cast; ring
  have e2 : ((t : ℂ) * (((a * d - 0 ^ 2) / d : ℝ) : ℂ)) = ((t * a : ℝ) : ℂ) := by
    push_cast; field_simp; ring
  rw [e1, e2, hta, htd]
  push_cast
  ring

/-- `(t d)^{1/2} (t a)^{1/2} = t √(a d)`: the normalisation constant of the diagonal form. -/
theorem diag_factor {a d t : ℝ} (ha : 0 < a) (hd : 0 < d) (ht : 0 < t) :
    (t * d) ^ (1 / 2 : ℝ) * (t * a) ^ (1 / 2 : ℝ) = t * Real.sqrt (a * d) := by
  rw [← Real.sqrt_eq_rpow, ← Real.sqrt_eq_rpow, ← Real.sqrt_mul (by positivity)]
  have : t * d * (t * a) = t ^ 2 * (a * d) := by ring
  rw [this, Real.sqrt_mul (by positivity), Real.sqrt_sq ht.le]

/-- Negative control off the identity form: dropping the normalisation constant gives a false statement,
`D2 1 4 1 ≠ S1(1) S1(1/4)` (the constant is `1/2`, not `1`). -/
theorem D2_inversion_without_factor_false :
    D2 1 4 1 ≠ ((S1 (1 / (1 * 1)) : ℝ) : ℂ) * ((S1 (1 / (1 * 4)) : ℝ) : ℂ) := by
  intro h
  have h4 := D2_inversion (a := 1) (d := 4) (t := 1) one_pos (by norm_num) one_pos
  have hf : (1 / ((1 * 4 : ℝ) ^ (1 / 2 : ℝ) * (1 * 1 : ℝ) ^ (1 / 2 : ℝ)) : ℝ) = 1 / 2 := by
    rw [diag_factor one_pos (by norm_num) one_pos]
    have : Real.sqrt (1 * 4) = 2 := by
      rw [show (1 * 4 : ℝ) = 2 ^ 2 by norm_num]; exact Real.sqrt_sq (by norm_num)
    rw [this]; norm_num
  rw [hf, h] at h4
  have hP : ((S1 (1 / (1 * 1)) : ℝ) : ℂ) * ((S1 (1 / (1 * 4)) : ℝ) : ℂ) ≠ 0 := by
    have h1 := S1_pos (t := 1 / (1 * 1)) (by norm_num)
    have h2 := S1_pos (t := 1 / (1 * 4)) (by norm_num)
    exact mul_ne_zero (by exact_mod_cast h1.ne') (by exact_mod_cast h2.ne')
  apply hP
  have : (((S1 (1 / (1 * 1)) : ℝ) : ℂ) * ((S1 (1 / (1 * 4)) : ℝ) : ℂ)) * (1 - 1 / 2) = 0 := by
    simp only [Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_ofNat] at h4
    linear_combination h4
  have h12 : (1 - 1 / 2 : ℂ) ≠ 0 := by norm_num
  exact (mul_eq_zero.mp this).resolve_right h12

end diag


section mix

open ContinuousMap

variable {X : Type*} [TopologicalSpace X] [CompactSpace X]

/-- A continuous positive lower bound on a compact space. -/
theorem exists_pos_lower (g : C(X, ℝ)) (hg : ∀ t, 0 < g t) : ∃ δ : ℝ, 0 < δ ∧ ∀ t, δ ≤ g t := by
  rcases isEmpty_or_nonempty X with hX | hX
  · exact ⟨1, one_pos, fun t => (hX.false t).elim⟩
  · obtain ⟨t₀, -, ht₀⟩ := isCompact_univ.exists_isMinOn Set.univ_nonempty g.continuous.continuousOn
    exact ⟨g t₀, hg t₀, fun t => ht₀ (Set.mem_univ t)⟩

theorem summable_exp_qf {c : ℝ} (hc : 0 < c) {a b d : ℝ} (ha : 0 < a) (hD : 0 < a * d - b ^ 2) (s₁ s₂ : ℝ) :
    Summable (fun p : ℤ × ℤ => rexp (-π * c * qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂))) := by
  have h := (summable_qf (w := (c : ℂ)) (by simpa using hc) ha hD s₁ s₂ 0 0).norm
  refine h.congr (fun p => ?_)
  rw [norm_exp]
  simp

/-- The normalising factor `K(t)` of `poisson2_gauss` for the parameter `z t`. -/
noncomputable def Kfac (z : ℂ) (d D : ℝ) : ℂ :=
  1 / (z * d) ^ (1 / 2 : ℂ) * (1 / (z * ((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ))

theorem continuous_Kfac {z : X → ℂ} (hz : Continuous z) (hre : ∀ t, 0 < (z t).re) {d D : ℝ} (hd : 0 < d)
    (hD : 0 < D) : Continuous (fun t => Kfac (z t) d D) := by
  have h1 : ∀ t, z t * (d : ℂ) ∈ Complex.slitPlane := fun t => by
    rw [Complex.mem_slitPlane_iff]; left; simpa [mul_comm] using mul_pos (hre t) hd
  have h2 : ∀ t, z t * ((D / d : ℝ) : ℂ) ∈ Complex.slitPlane := fun t => by
    rw [Complex.mem_slitPlane_iff]; left; simpa [mul_comm] using mul_pos (hre t) (div_pos hD hd)
  have c1 : Continuous (fun t => (z t * (d : ℂ)) ^ (1 / 2 : ℂ)) :=
    (hz.mul continuous_const).cpow continuous_const (fun t => h1 t)
  have c2 : Continuous (fun t => (z t * ((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ)) :=
    (hz.mul continuous_const).cpow continuous_const (fun t => h2 t)
  have n1 : ∀ t, (z t * (d : ℂ)) ^ (1 / 2 : ℂ) ≠ 0 := fun t => by
    rw [Ne, Complex.cpow_eq_zero_iff]; rintro ⟨h, -⟩
    exact (Complex.slitPlane_ne_zero (h1 t)) h
  have n2 : ∀ t, (z t * ((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ) ≠ 0 := fun t => by
    rw [Ne, Complex.cpow_eq_zero_iff]; rintro ⟨h, -⟩
    exact (Complex.slitPlane_ne_zero (h2 t)) h
  unfold Kfac
  exact (continuous_const.div c1 n1).mul (continuous_const.div c2 n2)



theorem qf_nonneg {a b d : ℝ} (ha : 0 < a) (hD : 0 < a * d - b ^ 2) (x y : ℝ) : 0 ≤ qf a b d x y := by
  refine le_trans ?_ (qf_ge ha hD x y)
  have hd : 0 < d := by nlinarith [sq_nonneg b]
  have : 0 < (a * d - b ^ 2) / (a + d) := div_pos hD (by linarith)
  positivity

variable (u z : C(X, ℂ)) (a b d s₁ s₂ : ℝ)

/-- Atom family `t ↦ u(t) exp(-π z(t) Q(p + s))`, as elements of `C(X, ℂ)`. -/
noncomputable def atomC (p : ℤ × ℤ) : C(X, ℂ) :=
  ⟨fun t => u t * cexp (-π * z t * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ)), by
    have := u.continuous; have := z.continuous; fun_prop⟩

/-- Dual atom family `t ↦ u(t) K(t) exp(-π/(z(t) D) Q*(p) + 2π i ⟨p, s⟩)`. -/
noncomputable def dualC (hz : ∀ t, 0 < (z t).re) (hd : 0 < d) (hD : 0 < a * d - b ^ 2) (p : ℤ × ℤ) : C(X, ℂ) :=
  ⟨fun t => u t * Kfac (z t) d (a * d - b ^ 2) *
      cexp (-π / (z t * ((a * d - b ^ 2 : ℝ) : ℂ)) * (qf d (-b) a p.1 p.2 : ℂ) +
        2 * π * I * (((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂ : ℝ) : ℂ)), by
    have hK := continuous_Kfac z.continuous hz hd hD
    have hne : ∀ t, z t * ((a * d - b ^ 2 : ℝ) : ℂ) ≠ 0 := fun t => by
      have h0 : z t ≠ 0 := fun h => by simpa [h] using hz t
      exact mul_ne_zero h0 (by exact_mod_cast hD.ne')
    have hu := u.continuous; have hzc := z.continuous
    refine (hu.mul hK).mul (Complex.continuous_exp.comp ?_)
    refine Continuous.add (Continuous.mul (Continuous.div continuous_const (by fun_prop) hne)
      continuous_const) continuous_const⟩


theorem atomC_apply (p : ℤ × ℤ) (t : X) : atomC u z a b d s₁ s₂ p t =
    u t * cexp (-π * z t * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ)) := rfl

theorem dualC_apply (hz : ∀ t, 0 < (z t).re) (hd : 0 < d) (hD : 0 < a * d - b ^ 2) (p : ℤ × ℤ) (t : X) :
    dualC u z a b d s₁ s₂ hz hd hD p t = u t * Kfac (z t) d (a * d - b ^ 2) *
      cexp (-π / (z t * ((a * d - b ^ 2 : ℝ) : ℂ)) * (qf d (-b) a p.1 p.2 : ℂ) +
        2 * π * I * (((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂ : ℝ) : ℂ)) := rfl

theorem summable_atomC (hz : ∀ t, 0 < (z t).re) (ha : 0 < a) (hD : 0 < a * d - b ^ 2) :
    Summable (atomC u z a b d s₁ s₂) := by
  obtain ⟨δ, hδ, hδz⟩ := exists_pos_lower ⟨fun t => (z t).re, by fun_prop⟩ hz
  refine Summable.of_norm_bounded (((summable_exp_qf (c := δ) hδ ha hD s₁ s₂)).mul_left ‖u‖) (fun p => ?_)
  refine (ContinuousMap.norm_le _ (by positivity)).2 (fun t => ?_)
  have hq := qf_nonneg ha hD ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂)
  have he : -π * z t * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ) =
      (-π * z t) * ((qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℝ) : ℂ) + I * ((0 : ℝ) : ℂ) := by
    push_cast; ring
  change ‖u t * cexp (-π * z t * (qf a b d ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂) : ℂ))‖ ≤ _
  rw [norm_mul, he, norm_cexp_re]
  refine mul_le_mul (u.norm_coe_le_norm t) ?_ (Real.exp_pos _).le (norm_nonneg _)
  apply Real.exp_le_exp.mpr
  have : (-(π : ℂ) * z t).re = -π * (z t).re := by simp
  rw [this]
  have h2 : δ ≤ (z t).re := hδz t
  nlinarith [mul_nonneg (mul_nonneg Real.pi_pos.le (sub_nonneg.2 h2)) hq]

theorem summable_dualC (hz : ∀ t, 0 < (z t).re) (ha : 0 < a) (hd : 0 < d) (hD : 0 < a * d - b ^ 2) :
    Summable (dualC u z a b d s₁ s₂ hz hd hD) := by
  have hDc : (((a * d - b ^ 2 : ℝ) : ℂ)) ≠ 0 := by exact_mod_cast hD.ne'
  have hzne : ∀ t, z t * ((a * d - b ^ 2 : ℝ) : ℂ) ≠ 0 := fun t => by
    have h0 : z t ≠ 0 := fun h => by simpa [h] using hz t
    exact mul_ne_zero h0 hDc
  have hre : ∀ t, 0 < ((z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹).re := fun t =>
    re_inv_pos (by rw [mul_comm, re_ofReal_mul]; exact mul_pos hD (hz t))
  obtain ⟨w, hw, hwz⟩ := exists_pos_lower (X := X)
    ⟨fun t => ((z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹).re, by
      have := z.continuous
      have h := (Complex.continuous_re.comp (Continuous.inv₀ (this.mul continuous_const) hzne))
      exact h⟩ hre
  have hK := continuous_Kfac z.continuous hz hd hD
  let Kc : C(X, ℂ) := ⟨fun t => Kfac (z t) d (a * d - b ^ 2), hK⟩
  have hD' : 0 < d * a - (-b) ^ 2 := by nlinarith
  refine Summable.of_norm_bounded
    (((summable_exp_qf (c := w) hw hd hD' 0 0).mul_left (‖u‖ * ‖Kc‖))) (fun p => ?_)
  refine (ContinuousMap.norm_le _ (by positivity)).2 (fun t => ?_)
  have hq := qf_nonneg hd hD' (p.1 : ℝ) (p.2 : ℝ)
  have hq' : qf d (-b) a (p.1 : ℝ) (p.2 : ℝ) = qf d (-b) a (((p.1 : ℝ)) + 0) (((p.2 : ℝ)) + 0) := by simp
  have he : -π / (z t * ((a * d - b ^ 2 : ℝ) : ℂ)) * (qf d (-b) a p.1 p.2 : ℂ) +
        2 * π * I * (((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂ : ℝ) : ℂ) =
      (-π * (z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹) * ((qf d (-b) a p.1 p.2 : ℝ) : ℂ) +
        I * ((2 * π * ((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂) : ℝ) : ℂ) := by
    push_cast; ring
  change ‖u t * Kfac (z t) d (a * d - b ^ 2) * cexp (-π / (z t * ((a * d - b ^ 2 : ℝ) : ℂ)) *
    (qf d (-b) a p.1 p.2 : ℂ) + 2 * π * I * (((p.1 : ℝ) * s₁ + (p.2 : ℝ) * s₂ : ℝ) : ℂ))‖ ≤ _
  rw [norm_mul, he, norm_cexp_re]
  have hb : ‖u t * Kfac (z t) d (a * d - b ^ 2)‖ ≤ ‖u‖ * ‖Kc‖ := by
    rw [norm_mul]
    exact mul_le_mul (u.norm_coe_le_norm t) (Kc.norm_coe_le_norm t) (norm_nonneg _) (norm_nonneg _)
  refine mul_le_mul hb ?_ (Real.exp_pos _).le (by positivity)
  simp only [add_zero]
  apply Real.exp_le_exp.mpr
  have : (-(π : ℂ) * (z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹).re = -π * ((z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹).re := by
    simp
  rw [this]
  have h2 : w ≤ ((z t * ((a * d - b ^ 2 : ℝ) : ℂ))⁻¹).re := hwz t
  nlinarith [mul_nonneg (mul_nonneg Real.pi_pos.le (sub_nonneg.2 h2)) hq]


/-- **Mixture Poisson, Banach-space form.** In `C(X, ℂ)` (`X` compact), for continuous `z` with `Re z > 0`:
`Σ_p atom_p = Σ_p dual_p`. Proof: evaluate at `t` (`evalCLM.map_tsum`), then `poisson2_gauss` at `z t`. -/
theorem mix_poisson2_cm (hz : ∀ t, 0 < (z t).re) (ha : 0 < a) (hd : 0 < d) (hD : 0 < a * d - b ^ 2) :
    ∑' p, atomC u z a b d s₁ s₂ p = ∑' p, dualC u z a b d s₁ s₂ hz hd hD p := by
  ext t
  have h1 := (ContinuousMap.evalCLM ℂ t).map_tsum (summable_atomC u z a b d s₁ s₂ hz ha hD)
  have h2 := (ContinuousMap.evalCLM ℂ t).map_tsum (summable_dualC u z a b d s₁ s₂ hz ha hd hD)
  simp only [ContinuousMap.evalCLM_apply] at h1 h2
  rw [h1, h2]
  have hP := poisson2_gauss (hz t) ha hD s₁ s₂
  simp only [atomC_apply, dualC_apply]
  rw [tsum_mul_left, hP, tsum_mul_left (a := u t * Kfac (z t) d (a * d - b ^ 2))]
  simp only [Kfac]
  ring

/-- **Mixture Poisson for any continuous linear functional** (e.g. integration against a finite measure on `X`,
or upstream's `tailSpectral a`, `finiteSpectral a` on `C(Spectrum, ℂ)`). -/
theorem mix_poisson2 (hz : ∀ t, 0 < (z t).re) (ha : 0 < a) (hd : 0 < d) (hD : 0 < a * d - b ^ 2)
    (Λ : C(X, ℂ) →L[ℂ] ℂ) :
    ∑' p, Λ (atomC u z a b d s₁ s₂ p) = ∑' p, Λ (dualC u z a b d s₁ s₂ hz hd hD p) := by
  rw [← Λ.map_tsum (summable_atomC u z a b d s₁ s₂ hz ha hD),
    ← Λ.map_tsum (summable_dualC u z a b d s₁ s₂ hz ha hd hD), mix_poisson2_cm u z a b d s₁ s₂ hz ha hd hD]

end mix

section lattice

/-- `(z c)^s = z^s c^s` for `c > 0` real, `z ≠ 0` (principal branches; `log (c z) = log c + log z`). -/
theorem cpow_mul_ofReal_pos {z : ℂ} (hz : z ≠ 0) {c : ℝ} (hc : 0 < c) (r : ℂ) :
    (z * (c : ℂ)) ^ r = z ^ r * (c : ℂ) ^ r := by
  have hc0 : (c : ℂ) ≠ 0 := by exact_mod_cast hc.ne'
  rw [Complex.cpow_def_of_ne_zero (mul_ne_zero hz hc0), Complex.cpow_def_of_ne_zero hz,
    Complex.cpow_def_of_ne_zero hc0, ← Complex.exp_add, mul_comm z, Complex.log_ofReal_mul hc hz]
  congr 1
  rw [Complex.ofReal_log hc.le]
  ring

/-- For `Re z > 0`, `d, D > 0`: `K(z) = 1 / (z √D)`, so the normalisation of `poisson2_gauss` is `1 / (z · covol)`
when `D = covol²`. -/
theorem Kfac_eq {z : ℂ} (hz : 0 < z.re) {d D : ℝ} (hd : 0 < d) (hD : 0 < D) :
    Kfac z d D = 1 / (z * ((Real.sqrt D : ℝ) : ℂ)) := by
  have hz0 : z ≠ 0 := fun h => by simp [h] at hz
  have hdD : 0 < D / d := div_pos hD hd
  unfold Kfac
  rw [cpow_mul_ofReal_pos hz0 hd (1 / 2 : ℂ), cpow_mul_ofReal_pos hz0 hdD (1 / 2 : ℂ)]
  have e1 : (z ^ (1 / 2 : ℂ)) * (z ^ (1 / 2 : ℂ)) = z := by
    rw [← Complex.cpow_add _ _ hz0]; norm_num
  have e2 : ((d : ℂ)) ^ (1 / 2 : ℂ) * (((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ) = ((Real.sqrt D : ℝ) : ℂ) := by
    rw [← Complex.mul_cpow_ofReal_nonneg hd.le hdD.le, ← Complex.ofReal_mul, mul_div_cancel₀ _ hd.ne']
    have : (D : ℂ) ^ (1 / 2 : ℂ) = ((D ^ (1 / 2 : ℝ) : ℝ) : ℂ) := by
      rw [Complex.ofReal_cpow hD.le]; norm_num
    rw [this, ← Real.sqrt_eq_rpow]
  have hs : ((Real.sqrt D : ℝ) : ℂ) ≠ 0 := by exact_mod_cast (Real.sqrt_pos.2 hD).ne'
  have h1 : z ^ (1 / 2 : ℂ) ≠ 0 := by
    intro h; rw [h] at e1; simp at e1; exact hz0 e1.symm
  have h2 : (d : ℂ) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, Complex.cpow_eq_zero_iff]; rintro ⟨h, -⟩; exact hd.ne' (by exact_mod_cast h)
  have h3 : (((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ) ≠ 0 := by
    rw [Ne, Complex.cpow_eq_zero_iff]; rintro ⟨h, -⟩; exact hdD.ne' (by exact_mod_cast h)
  field_simp
  rw [← e2]
  linear_combination (-(d : ℂ) ^ (1 / 2 : ℂ) * (((D / d : ℝ) : ℂ)) ^ (1 / 2 : ℂ)) * e1


section gram

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] (e₁ e₂ : E)

/-- Gram form: `‖x e₁ + y e₂‖² = Q(x, y)` with `Q = qf ‖e₁‖² ⟨e₁,e₂⟩ ‖e₂‖²`. -/
theorem norm_sq_comb (x y : ℝ) :
    ‖x • e₁ + y • e₂‖ ^ 2 = qf (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) x y := by
  rw [norm_add_sq_real, norm_smul, norm_smul, inner_smul_left, inner_smul_right]
  simp only [qf, Real.norm_eq_abs, mul_pow, sq_abs, conj_trivial]
  ring

/-- The explicit dual-lattice vector `ξ_p = ((p₁ d - p₂ b) e₁ + (p₂ a - p₁ b) e₂) / D` for the Gram data. -/
noncomputable def dualVec (p₁ p₂ : ℝ) : E :=
  ((p₁ * ‖e₂‖ ^ 2 - p₂ * inner ℝ e₁ e₂) / (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2)) • e₁ +
  ((p₂ * ‖e₁‖ ^ 2 - p₁ * inner ℝ e₁ e₂) / (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2)) • e₂

theorem norm_sq_dualVec (hD : 0 < ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) (p₁ p₂ : ℝ) :
    ‖dualVec e₁ e₂ p₁ p₂‖ ^ 2 =
      qf (‖e₂‖ ^ 2) (-(inner ℝ e₁ e₂)) (‖e₁‖ ^ 2) p₁ p₂ / (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) := by
  rw [dualVec, norm_sq_comb]
  simp only [qf]
  field_simp
  ring

/-- Pairing with the dual vector recovers the coordinates: `⟨ξ_p, x e₁ + y e₂⟩ = p₁ x + p₂ y`. -/
theorem inner_dualVec (hD : 0 < ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) (p₁ p₂ x y : ℝ) :
    inner ℝ (dualVec e₁ e₂ p₁ p₂) (x • e₁ + y • e₂) = p₁ * x + p₂ * y := by
  have hc : inner ℝ e₂ e₁ = inner ℝ e₁ e₂ := real_inner_comm _ _
  simp only [dualVec, inner_add_left, inner_add_right, real_inner_smul_left, real_inner_smul_right,
    real_inner_self_eq_norm_sq, hc]
  set D := ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2 with hDdef
  have hD0 : D ≠ 0 := hD.ne'
  field_simp
  rw [hDdef]
  ring

end gram

section lattice_scalar

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] (e₁ e₂ : E)

/-- **Shifted Gaussian Poisson on a rank-2 lattice coset, in Gram coordinates.** For `Re z > 0`, independent
`e₁, e₂` (`‖e₁‖² > 0`, Gram determinant `D > 0`), the coset `c + Λ`, `c = s₁ e₁ + s₂ e₂`, `Λ = ℤ e₁ + ℤ e₂`:
`Σ_{λ ∈ Λ} exp(-π z ‖c + λ‖²) = (1/(z √D)) Σ_{p ∈ ℤ²} exp(-π ‖ξ_p‖²/z + 2π i ⟨ξ_p, c⟩)`,
where `ξ_p` runs over the dual lattice `Λ*` (basis dual to `e`) and `√D = covol(Λ)`. -/
theorem lattice_gauss_poisson {z : ℂ} (hz : 0 < z.re) (ha : 0 < ‖e₁‖ ^ 2)
    (hD : 0 < ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) (s₁ s₂ : ℝ) :
    ∑' p : ℤ × ℤ, cexp (-π * z * ((‖(s₁ • e₁ + s₂ • e₂) + ((p.1 : ℝ) • e₁ + (p.2 : ℝ) • e₂)‖ ^ 2 : ℝ) : ℂ)) =
      1 / (z * ((Real.sqrt (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) : ℝ) : ℂ)) *
        ∑' p : ℤ × ℤ, cexp (-π / z * ((‖dualVec e₁ e₂ p.1 p.2‖ ^ 2 : ℝ) : ℂ) +
          2 * π * I * ((inner ℝ (dualVec e₁ e₂ p.1 p.2) (s₁ • e₁ + s₂ • e₂) : ℝ) : ℂ)) := by
  have hd : 0 < ‖e₂‖ ^ 2 := by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]
  have h := poisson2_gauss hz ha hD s₁ s₂
  have hK : (1 / (z * (‖e₂‖ ^ 2 : ℝ)) ^ (1 / 2 : ℂ) *
      (1 / (z * (((‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) / ‖e₂‖ ^ 2 : ℝ) : ℂ)) ^ (1 / 2 : ℂ))) =
      1 / (z * ((Real.sqrt (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) : ℝ) : ℂ)) :=
    Kfac_eq hz hd hD
  refine Eq.trans ?_ (h.trans ?_)
  · apply tsum_congr; intro p
    congr 2
    have := norm_sq_comb e₁ e₂ ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂)
    rw [← this]
    congr 3
    rw [add_smul, add_smul]
    abel
  · rw [hK]
    congr 1
    apply tsum_congr; intro p
    congr 1
    have hn := norm_sq_dualVec e₁ e₂ hD p.1 p.2
    have hi := inner_dualVec e₁ e₂ hD p.1 p.2 s₁ s₂
    rw [hn, hi]
    have hD0 : ((‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2 : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
    have hz0 : z ≠ 0 := fun h => by simp [h] at hz
    push_cast
    field_simp
    try ring

end lattice_scalar

section lattice_mix

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E] (e₁ e₂ : E)
  {X : Type*} [TopologicalSpace X] [CompactSpace X] (u z : C(X, ℂ)) (s₁ s₂ : ℝ)

theorem atomC_apply_norm (p : ℤ × ℤ) (t : X) :
    atomC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ p t =
      u t * cexp (-π * z t *
        ((‖(s₁ • e₁ + s₂ • e₂) + ((p.1 : ℝ) • e₁ + (p.2 : ℝ) • e₂)‖ ^ 2 : ℝ) : ℂ)) := by
  rw [atomC_apply]
  congr 3
  rw [← norm_sq_comb e₁ e₂ ((p.1 : ℝ) + s₁) ((p.2 : ℝ) + s₂)]
  congr 3
  rw [add_smul, add_smul]
  abel

theorem dualC_apply_norm (hz : ∀ t, 0 < (z t).re) (ha : 0 < ‖e₁‖ ^ 2)
    (hD : 0 < ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) (p : ℤ × ℤ) (t : X) :
    dualC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ hz
        (by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]) hD p t =
      u t * (1 / (z t * ((Real.sqrt (‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) : ℝ) : ℂ))) *
        cexp (-π / z t * ((‖dualVec e₁ e₂ p.1 p.2‖ ^ 2 : ℝ) : ℂ) +
          2 * π * I * ((inner ℝ (dualVec e₁ e₂ p.1 p.2) (s₁ • e₁ + s₂ • e₂) : ℝ) : ℂ)) := by
  have hd : 0 < ‖e₂‖ ^ 2 := by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]
  rw [dualC_apply, Kfac_eq (hz t) hd hD, norm_sq_dualVec e₁ e₂ hD, inner_dualVec e₁ e₂ hD]
  have hD0 : ((‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2 : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  have hz0 : z t ≠ 0 := fun h => by simpa [h] using hz t
  congr 2
  push_cast
  field_simp

/-- **Gaussian-superposition Poisson on a rank-2 lattice coset.** For every continuous linear functional `Λ` of
`C(X, ℂ)` (`X` compact) and continuous `u`, `z` with `Re z > 0`:
`Σ_p Λ(t ↦ u(t) e^{-π z(t) ‖c + λ_p‖²}) = Σ_p Λ(t ↦ u(t)/(z(t) √D) e^{-π ‖ξ_p‖²/z(t) + 2π i ⟨ξ_p, c⟩})`.
With `Λ = ℓ ∘ (atom)` this is the periodic Poisson identity for a function `f(x) = Λ(t ↦ u(t) e^{-π z(t) ‖x‖²})`
and its Fourier transform `f̂(ξ) = Λ(t ↦ u(t) z(t)⁻¹ e^{-π ‖ξ‖²/z(t)})` (Gaussian Fourier transform in rank 2). -/
theorem mix_lattice_poisson (hz : ∀ t, 0 < (z t).re) (ha : 0 < ‖e₁‖ ^ 2)
    (hD : 0 < ‖e₁‖ ^ 2 * ‖e₂‖ ^ 2 - (inner ℝ e₁ e₂) ^ 2) (Λ : C(X, ℂ) →L[ℂ] ℂ) :
    ∑' p : ℤ × ℤ, Λ (atomC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ p) =
      ∑' p : ℤ × ℤ, Λ (dualC u z (‖e₁‖ ^ 2) (inner ℝ e₁ e₂) (‖e₂‖ ^ 2) s₁ s₂ hz
        (by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]) hD p) :=
  mix_poisson2 u z _ _ _ s₁ s₂ hz ha (by nlinarith [sq_nonneg (inner ℝ e₁ e₂)]) hD Λ

end lattice_mix

end lattice

end TriangularPeriodic.Poisson2

#print axioms TriangularPeriodic.Poisson2.D2_inversion
#print axioms TriangularPeriodic.Poisson2.D2_inversion_1D
#print axioms TriangularPeriodic.Poisson2.D2_inversion_without_factor_false
#print axioms TriangularPeriodic.Poisson2.mix_poisson2_cm
#print axioms TriangularPeriodic.Poisson2.mix_poisson2
#print axioms TriangularPeriodic.Poisson2.Kfac_eq
#print axioms TriangularPeriodic.Poisson2.lattice_gauss_poisson
#print axioms TriangularPeriodic.Poisson2.atomC_apply_norm
#print axioms TriangularPeriodic.Poisson2.dualC_apply_norm
#print axioms TriangularPeriodic.Poisson2.mix_lattice_poisson
