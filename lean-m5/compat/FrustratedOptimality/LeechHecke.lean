/-
  LeechHecke.lean — Leech track, milestone M2e of `lean/ROADMAP_LEECH.md` (section 3):
  an explicit Hecke bound for Ramanujan's τ,

      ‖τ(n)‖ ≤ (6/5) n⁶     for all n ≥ 1.

  Steps.
  1. |Δ(z)| ≤ e^{−2πy} · exp(24 r/(1−r)), r = e^{−2πy}, from the product formula for Δ.
  2. On the fundamental domain 𝒟 (y ≥ √3/2), using y⁶e^{−2πy} ≤ (3/π)⁶e^{−6}:
     |Δ(z)| y⁶ ≤ (6/5) e^{−2π}.
  3. |Δ(z)| y⁶ is SL(2,ℤ)-invariant, so the bound holds on the whole upper half-plane.
  4. τ(n) = ∫₀¹ q^{−n} Δ(u + i/n) du, with |q^{−n}| = e^{2π} and y = 1/n.

  Deligne's bound is not used and not proved.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechTau
import Mathlib.NumberTheory.ModularForms.Petersson
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.Complex.ExponentialBounds

open UpperHalfPlane ModularForm ModularFormClass MatrixGroups ModularGroup
open Function Finset
open scoped Modular Real

namespace FrustratedOptimality.Leech

/-- |Δ(z)| ≤ e^{−2πy} exp(24 r/(1−r)) with r = e^{−2πy}. -/
theorem norm_discriminant_le_exp (z : ℍ) :
    ‖ModularForm.discriminant z‖ ≤
      Real.exp (-(2 * π * z.im)) *
        Real.exp (24 * (Real.exp (-(2 * π * z.im)) / (1 - Real.exp (-(2 * π * z.im))))) := by
  set r : ℝ := Real.exp (-(2 * π * z.im)) with hr
  have hr0 : 0 ≤ r := (Real.exp_pos _).le
  have hr1 : r < 1 := by
    rw [hr, Real.exp_lt_one_iff]
    have := mul_pos (mul_pos two_pos Real.pi_pos) z.im_pos
    linarith
  have hq : ‖Periodic.qParam 1 (z : ℂ)‖ = r := by
    rw [Periodic.norm_qParam, hr]
    congr 1
    rw [UpperHalfPlane.coe_im]
    ring
  have heta : ∀ n : ℕ, ‖eta_q n (z : ℂ)‖ = r ^ (n + 1) := by
    intro n
    rw [eta_q_eq_pow, norm_pow]
    refine congrArg (· ^ (n + 1)) ?_
    rw [hr, Complex.norm_exp]
    congr 1
    simp [Complex.mul_re, Complex.mul_im]
  have hmul : Multipliable fun n : ℕ => (1 - eta_q n (z : ℂ)) ^ 24 :=
    (ModularForm.multipliableLocallyUniformlyOn_eta.multipliable z.2).pow 24
  have hprod : ‖∏' n : ℕ, (1 - eta_q n (z : ℂ)) ^ 24‖ ≤ Real.exp (24 * (r / (1 - r))) := by
    refine le_of_tendsto' (Filter.Tendsto.norm hmul.hasProd) fun t => ?_
    rw [norm_prod]
    calc ∏ n ∈ t, ‖(1 - eta_q n (z : ℂ)) ^ 24‖
        ≤ ∏ n ∈ t, Real.exp (24 * r ^ (n + 1)) := by
          refine Finset.prod_le_prod₀ (fun _ _ => norm_nonneg _) fun n _ => ?_
          rw [norm_pow, show (24 : ℝ) * r ^ (n + 1) = ((24 : ℕ) : ℝ) * r ^ (n + 1) by norm_num,
            Real.exp_nat_mul]
          refine pow_le_pow_left₀ (norm_nonneg _) ?_ 24
          calc ‖1 - eta_q n (z : ℂ)‖ ≤ ‖(1 : ℂ)‖ + ‖eta_q n (z : ℂ)‖ := norm_sub_le _ _
            _ = r ^ (n + 1) + 1 := by rw [norm_one, heta, add_comm]
            _ ≤ Real.exp (r ^ (n + 1)) := Real.add_one_le_exp _
      _ = Real.exp (∑ n ∈ t, 24 * r ^ (n + 1)) := (Real.exp_sum _ _).symm
      _ ≤ Real.exp (24 * (r / (1 - r))) := by
          rw [Real.exp_le_exp, ← mul_sum]
          refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
          have hs : Summable fun n : ℕ => r * r ^ n :=
            (summable_geometric_of_lt_one hr0 hr1).mul_left r
          have hsum : ∑' n : ℕ, r * r ^ n = r / (1 - r) := by
            rw [tsum_mul_left, tsum_geometric_of_lt_one hr0 hr1, div_eq_mul_inv]
          rw [← hsum]
          simp_rw [pow_succ']
          exact hs.sum_le_tsum t fun n _ => by positivity
  rw [ModularForm.discriminant_eq_q_prod, norm_mul, hq]
  exact mul_le_mul_of_nonneg_left hprod hr0

/-- y⁶ e^{−2πy} ≤ (3/π)⁶ e^{−6}. -/
theorem pow_six_mul_exp_le {y : ℝ} (hy : 0 ≤ y) :
    y ^ 6 * Real.exp (-(2 * π * y)) ≤ (3 / π) ^ 6 * Real.exp (-6) := by
  have hπ := Real.pi_pos
  have h1 : π * y / 3 ≤ Real.exp (π * y / 3 - 1) := by
    have := Real.add_one_le_exp (π * y / 3 - 1)
    linarith
  have h2 : (π * y / 3) ^ 6 ≤ Real.exp (2 * π * y - 6) := by
    calc (π * y / 3) ^ 6 ≤ Real.exp (π * y / 3 - 1) ^ 6 :=
          pow_le_pow_left₀ (by positivity) h1 6
      _ = Real.exp (2 * π * y - 6) := by
          rw [← Real.exp_nat_mul]
          congr 1
          push_cast
          ring
  have h3 : y ^ 6 = (3 / π) ^ 6 * (π * y / 3) ^ 6 := by
    rw [← mul_pow]
    congr 1
    field_simp
  calc y ^ 6 * Real.exp (-(2 * π * y))
      = (3 / π) ^ 6 * ((π * y / 3) ^ 6 * Real.exp (-(2 * π * y))) := by
        rw [h3]
        ring
    _ ≤ (3 / π) ^ 6 * (Real.exp (2 * π * y - 6) * Real.exp (-(2 * π * y))) := by
        gcongr
    _ = (3 / π) ^ 6 * Real.exp (-6) := by
        rw [← Real.exp_add]
        congr 2
        ring

/-- On the fundamental domain: |Δ(z)| y⁶ ≤ (6/5) e^{−2π}. -/
theorem norm_discriminant_mul_im_pow_six_le_of_mem_fd {z : ℍ} (hz : z ∈ 𝒟) :
    ‖ModularForm.discriminant z‖ * z.im ^ 6 ≤ 6 / 5 * Real.exp (-(2 * π)) := by
  have hπ1 := Real.pi_gt_d4
  have hπ2 := Real.pi_lt_d4
  have hy0 : 0 < z.im := z.im_pos
  have hy : 0.866 ≤ z.im := by
    have h := three_le_four_mul_im_sq_of_mem_fd hz
    nlinarith
  set r : ℝ := Real.exp (-(2 * π * z.im)) with hr
  have hr0 : 0 < r := Real.exp_pos _
  -- r ≤ 0.0048
  have hr_le : r ≤ 0.0048 := by
    have h544 : (5.44 : ℝ) ≤ 2 * π * z.im := by nlinarith
    have he5 : (148.4 : ℝ) ≤ Real.exp 5 := by
      rw [show (5 : ℝ) = ((5 : ℕ) : ℝ) * 1 by norm_num, Real.exp_nat_mul]
      calc (148.4 : ℝ) ≤ 2.7182818283 ^ 5 := by norm_num
        _ ≤ Real.exp 1 ^ 5 := pow_le_pow_left₀ (by norm_num) Real.exp_one_gt_d9.le 5
    have he044 : (1.44 : ℝ) ≤ Real.exp 0.44 := by
      have := Real.add_one_le_exp (0.44 : ℝ)
      norm_num at this ⊢
      linarith
    have he : (208.34 : ℝ) ≤ Real.exp 5.44 := by
      rw [show (5.44 : ℝ) = 5 + 0.44 by norm_num, Real.exp_add]
      calc (208.34 : ℝ) ≤ 148.4 * 1.44 := by norm_num
        _ ≤ Real.exp 5 * Real.exp 0.44 :=
            mul_le_mul he5 he044 (by norm_num) (Real.exp_pos _).le
    calc r ≤ Real.exp (-5.44) := by
          rw [hr, Real.exp_le_exp]
          linarith
      _ = (Real.exp 5.44)⁻¹ := Real.exp_neg _
      _ ≤ (208.34 : ℝ)⁻¹ := inv_anti₀ (by norm_num) he
      _ ≤ 0.0048 := by norm_num
  have hfrac : r / (1 - r) ≤ 0.00483 := by
    rw [div_le_iff₀ (by linarith)]
    linarith
  -- the exponent
  set x : ℝ := 2 * π - 6 + 24 * (r / (1 - r)) with hx
  have hx_le : x ≤ 0.45 := by rw [hx]; linarith
  have hexp045 : Real.exp 0.45 ≤ 1.572 := by
    have h := Real.exp_bound' (x := 0.45) (by norm_num) (by norm_num) (n := 3) (by norm_num)
    refine h.trans ?_
    norm_num [sum_range_succ, Nat.factorial]
  have h3π : (3 / π) ^ 6 ≤ (0.759 : ℝ) := by
    have h : 3 / π ≤ 3 / 3.1415 := by
      apply div_le_div_of_nonneg_left (by norm_num) (by norm_num) hπ1.le
    calc (3 / π) ^ 6 ≤ (3 / 3.1415 : ℝ) ^ 6 :=
          pow_le_pow_left₀ (by positivity) h 6
      _ ≤ 0.759 := by norm_num
  have hkey : (3 / π) ^ 6 * Real.exp x ≤ 6 / 5 := by
    calc (3 / π) ^ 6 * Real.exp x ≤ 0.759 * 1.572 :=
          mul_le_mul h3π ((Real.exp_le_exp.mpr hx_le).trans hexp045) (Real.exp_pos _).le
            (by norm_num)
      _ ≤ 6 / 5 := by norm_num
  calc ‖ModularForm.discriminant z‖ * z.im ^ 6
      ≤ (r * Real.exp (24 * (r / (1 - r)))) * z.im ^ 6 := by
        gcongr
        exact norm_discriminant_le_exp z
    _ = (z.im ^ 6 * r) * Real.exp (24 * (r / (1 - r))) := by ring
    _ ≤ ((3 / π) ^ 6 * Real.exp (-6)) * Real.exp (24 * (r / (1 - r))) := by
        exact mul_le_mul_of_nonneg_right (pow_six_mul_exp_le hy0.le) (Real.exp_pos _).le
    _ = ((3 / π) ^ 6 * Real.exp x) * Real.exp (-(2 * π)) := by
        rw [mul_assoc, mul_assoc, ← Real.exp_add, ← Real.exp_add]
        congr 2
        rw [hx]
        ring
    _ ≤ 6 / 5 * Real.exp (-(2 * π)) := mul_le_mul_of_nonneg_right hkey (Real.exp_pos _).le

/-- The norm of the Petersson product of Δ with itself is (|Δ(z)| y⁶)². -/
theorem norm_petersson_discriminant (z : ℍ) :
    ‖petersson 12 CuspForm.discriminant CuspForm.discriminant z‖ =
      (‖ModularForm.discriminant z‖ * z.im ^ 6) ^ 2 := by
  rw [petersson, CuspForm.coe_discriminant, norm_mul, norm_mul, Complex.norm_conj, norm_zpow,
    Complex.norm_real, Real.norm_of_nonneg z.im_pos.le, show (12 : ℤ) = ((12 : ℕ) : ℤ) by norm_num,
    zpow_natCast]
  ring

/-- |Δ(z)| y⁶ is invariant under SL(2,ℤ). -/
theorem norm_discriminant_mul_im_pow_six_smul (g : SL(2, ℤ)) (z : ℍ) :
    ‖ModularForm.discriminant (g • z)‖ * (g • z).im ^ 6 =
      ‖ModularForm.discriminant z‖ * z.im ^ 6 := by
  have h : ‖petersson 12 CuspForm.discriminant CuspForm.discriminant (g • z)‖ =
      ‖petersson 12 CuspForm.discriminant CuspForm.discriminant z‖ :=
    SlashInvariantFormClass.norm_petersson_smul (Γ := 𝒮ℒ)
      (g := Matrix.SpecialLinearGroup.mapGL ℝ g) ⟨g, rfl⟩
  rw [norm_petersson_discriminant, norm_petersson_discriminant] at h
  have h1 : 0 ≤ ‖ModularForm.discriminant (g • z)‖ * (g • z).im ^ 6 :=
    mul_nonneg (norm_nonneg _) (pow_nonneg (g • z).im_pos.le 6)
  have h2 : 0 ≤ ‖ModularForm.discriminant z‖ * z.im ^ 6 :=
    mul_nonneg (norm_nonneg _) (pow_nonneg z.im_pos.le 6)
  exact (sq_eq_sq₀ h1 h2).mp h

/-- **Explicit sup bound** on the whole upper half-plane: |Δ(z)| y⁶ ≤ (6/5) e^{−2π}. -/
theorem norm_discriminant_mul_im_pow_six_le (z : ℍ) :
    ‖ModularForm.discriminant z‖ * z.im ^ 6 ≤ 6 / 5 * Real.exp (-(2 * π)) := by
  obtain ⟨g, hg⟩ := exists_smul_mem_fd z
  rw [← norm_discriminant_mul_im_pow_six_smul g z]
  exact norm_discriminant_mul_im_pow_six_le_of_mem_fd hg

/-- **M2e, explicit Hecke bound.** ‖τ(n)‖ ≤ (6/5) n⁶ for n ≥ 1. -/
theorem norm_tau_le {n : ℕ} (hn : 1 ≤ n) : ‖tau n‖ ≤ 6 / 5 * (n : ℝ) ^ 6 := by
  have hnR : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  have ht : (0 : ℝ) < 1 / (n : ℝ) := by positivity
  rw [tau, ModularFormClass.qExpansion_coeff_eq_intervalIntegral (t := 1 / (n : ℝ))
    CuspForm.discriminant one_pos one_mem_strictPeriods_SL n ht]
  have hbound : ∀ u : ℝ,
      ‖1 / Periodic.qParam 1 (u + (1 / (n : ℝ) : ℝ) * Complex.I) ^ n *
        CuspForm.discriminant ⟨u + (1 / (n : ℝ) : ℝ) * Complex.I, by simpa using ht⟩‖
      ≤ 6 / 5 * (n : ℝ) ^ 6 := by
    intro u
    set w : ℍ := ⟨u + (1 / (n : ℝ) : ℝ) * Complex.I, by simpa using ht⟩ with hw
    have him : w.im = 1 / (n : ℝ) := by
      rw [← UpperHalfPlane.coe_im, hw]
      simp
    have hq : ‖Periodic.qParam 1 (u + (1 / (n : ℝ) : ℝ) * Complex.I) ^ n‖ =
        Real.exp (-(2 * π)) := by
      rw [norm_pow, Periodic.norm_qParam, ← Real.exp_nat_mul]
      congr 1
      have : (u + (1 / (n : ℝ) : ℝ) * Complex.I : ℂ).im = 1 / (n : ℝ) := by simp
      rw [this]
      field_simp
    have hΔ := norm_discriminant_mul_im_pow_six_le w
    rw [him, one_div, inv_pow, ← div_eq_mul_inv, div_le_iff₀ (by positivity)] at hΔ
    rw [norm_mul, norm_div, norm_one, hq, CuspForm.coe_discriminant, one_div_mul_eq_div,
      div_le_iff₀ (Real.exp_pos _)]
    exact hΔ.trans_eq (by ring)
  rw [norm_mul, show ‖(1 : ℂ) / ((1 : ℝ) : ℂ)‖ = 1 by simp, one_mul]
  have h := intervalIntegral.norm_integral_le_of_norm_le_const (a := (0 : ℝ)) (b := 1)
    (C := 6 / 5 * (n : ℝ) ^ 6) (fun u _ => hbound u)
  simpa using h

end FrustratedOptimality.Leech
