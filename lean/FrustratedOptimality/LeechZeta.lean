/-
  LeechZeta.lean — Leech track, normalisation on the level of Dirichlet series.

  For 12 < Re s, with a(n) = `leechCoeff n` (σ-formula) and τ(n) = `tau n` (coefficients of Δ),

      Σ a(n) n^{-s} = (65520/691) (ζ(s) ζ(s−11) − Σ τ(n) n^{-s}).

  Every series used converges absolutely on the region stated (`LSeries` is 0 where it diverges,
  so the summability lemmas are part of the content). Summability of Σ τ(n) n^{-s} for 7 < Re s
  comes from Mathlib's (non-explicit) Hecke bound τ(n) = O(n⁶).

  The lattice meaning of a(n) (M5) is NOT proved here.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechTau
import Mathlib.NumberTheory.LSeries.Dirichlet
import Mathlib.NumberTheory.LSeries.Linearity
import Mathlib.NumberTheory.ModularForms.Bounds

open UpperHalfPlane ModularForm ModularFormClass MatrixGroups
open ArithmeticFunction Finset LSeries Asymptotics Filter
open scoped ArithmeticFunction.zeta ArithmeticFunction.sigma

namespace FrustratedOptimality.Leech

/-- Σ τ(n) n^{-s} converges absolutely for Re s > 7. -/
theorem tau_LSeriesSummable {s : ℂ} (hs : 7 < s.re) : LSeriesSummable tau s := by
  refine LSeriesSummable_of_isBigO_rpow (x := 7) hs ?_
  have h := CuspFormClass.qExpansion_isBigO CuspForm.discriminant
  rw [Subgroup.strictWidthInfty_SL2Z] at h
  have e : ((12 : ℤ) : ℝ) / 2 = 7 - 1 := by norm_num
  rw [e] at h
  exact h

/-- Σ σ₁₁(n) n^{-s} converges absolutely for Re s > 12. -/
theorem sigma_eleven_LSeriesSummable {s : ℂ} (hs : 12 < s.re) :
    LSeriesSummable (fun n => (sigma 11 n : ℂ)) s := by
  refine LSeriesSummable_of_le_const_mul_rpow (x := 12) hs ⟨2, fun n _ => ?_⟩
  rw [show (12 : ℝ) - 1 = ((11 : ℕ) : ℝ) by norm_num, Real.rpow_natCast, Complex.norm_natCast]
  exact sigma_le_two_mul_pow (by norm_num : 2 ≤ 11) n

/-- Σ n¹¹ n^{-s} converges absolutely for Re s > 12. -/
theorem pow_eleven_LSeriesSummable {s : ℂ} (hs : 12 < s.re) :
    LSeriesSummable (fun n => (ArithmeticFunction.pow 11 n : ℂ)) s := by
  refine LSeriesSummable_of_le_const_mul_rpow (x := 12) hs ⟨1, fun n _ => ?_⟩
  rw [show (12 : ℝ) - 1 = ((11 : ℕ) : ℝ) by norm_num, Real.rpow_natCast, Complex.norm_natCast,
    pow_apply]
  simp

/-- Σ n¹¹ n^{-s} = ζ(s − 11) for Re s > 12. -/
theorem LSeries_pow_eleven {s : ℂ} (hs : 12 < s.re) :
    LSeries (fun n => (ArithmeticFunction.pow 11 n : ℂ)) s = riemannZeta (s - 11) := by
  have h1 : 1 < (s - 11).re := by
    rw [Complex.sub_re]
    norm_num
    linarith
  rw [zeta_eq_tsum_one_div_nat_cpow h1, LSeries]
  refine tsum_congr fun n => ?_
  rcases eq_or_ne n 0 with rfl | hn
  · have h0 : s - 11 ≠ 0 := by
      intro h
      rw [h] at h1
      norm_num at h1
    rw [term_zero, Nat.cast_zero, Complex.zero_cpow h0, div_zero]
  · have hnC : (n : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hn
    rw [term_of_ne_zero hn, pow_apply]
    simp only [show ¬ ((11 : ℕ) = 0 ∧ n = 0) by omega, ↓reduceIte, Nat.cast_pow]
    rw [Complex.cpow_sub _ _ hnC, show (11 : ℂ) = ((11 : ℕ) : ℂ) by norm_num,
      Complex.cpow_natCast, one_div_div]

/-- Σ σ₁₁(n) n^{-s} = ζ(s) ζ(s − 11) for Re s > 12. -/
theorem LSeries_sigma_eleven {s : ℂ} (hs : 12 < s.re) :
    LSeries (fun n => (sigma 11 n : ℂ)) s = riemannZeta s * riemannZeta (s - 11) := by
  have h1 : 1 < s.re := by linarith
  have hz : LSeriesSummable (fun n => (ζ n : ℂ)) s := LSeriesSummable_zeta_iff.mpr h1
  have hp := pow_eleven_LSeriesSummable hs
  have hconv : (fun n => (sigma 11 n : ℂ)) =
      LSeries.convolution (fun n => (ζ n : ℂ))
        (fun n => (ArithmeticFunction.pow 11 n : ℂ)) := by
    funext n
    rw [← zeta_mul_pow_eq_sigma, LSeries.convolution_def]
    simp only [ArithmeticFunction.mul_apply, Nat.cast_sum, Nat.cast_mul]
  rw [hconv, LSeries_convolution' hz hp, LSeries_pow_eleven hs]
  congr 1
  exact LSeries_zeta_eq_riemannZeta h1

/-- a(n) = (65520/691) (σ₁₁(n) − τ(n)) for n ≠ 0, as sequences. -/
theorem leechCoeff_eq_smul_sub {n : ℕ} (hn : n ≠ 0) :
    leechCoeff n = ((65520 / 691 : ℂ) • ((fun n => (sigma 11 n : ℂ)) - tau)) n := by
  have h := leechCoeff_eq_sigma_sub_tau (Nat.pos_of_ne_zero hn)
  simp only [Pi.smul_apply, Pi.sub_apply, smul_eq_mul]
  linear_combination (1 / 691 : ℂ) * h

/-- **Normalisation.** For Re s > 12,
Σ a(n) n^{-s} = (65520/691) (ζ(s) ζ(s−11) − Σ τ(n) n^{-s}). -/
theorem leech_LSeries_eq_zeta_sub_tau {s : ℂ} (hs : 12 < s.re) :
    LSeries leechCoeff s =
      65520 / 691 * (riemannZeta s * riemannZeta (s - 11) - LSeries tau s) := by
  have hσ := sigma_eleven_LSeriesSummable hs
  have hτ := tau_LSeriesSummable (s := s) (by linarith)
  rw [LSeries_congr (fun hn => leechCoeff_eq_smul_sub hn) s, LSeries_smul, LSeries_sub hσ hτ,
    LSeries_sigma_eleven hs]

end FrustratedOptimality.Leech
