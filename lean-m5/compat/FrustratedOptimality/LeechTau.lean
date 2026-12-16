/-
  LeechTau.lean — Leech track, milestone M1b of `lean/ROADMAP_LEECH.md` (section 3).

  τ(n) is the n-th q-expansion coefficient of the discriminant cusp form Δ (Mathlib's
  `CuspForm.discriminant`, Δ = η²⁴). We prove, for n ≥ 1,

      691 · a(n) = 65520 · (σ₁₁(n) − τ(n)),

  where a(n) = `leechCoeff n` is the σ-formula of `LeechCoeff.lean`, and τ(1..3) = 1, −24, 252.

  Method (template: Mathlib `ModularForm.discriminant_eq_E₄_cube_sub_E₆_sq`, `LevelOne/GradedRing.lean`):
  E₁₂ − E₆² is a level-1 modular form of weight 12 with constant term 0, hence a cusp form, hence
  c·Δ (dim S₁₂ = 1); comparing the coefficient of q gives c = 65520/691 + 1008 = 762048/691.
  Comparing the coefficient of qⁿ gives (762048/691) τ(n) = (65520/691) σ₁₁(n) + 1008 σ₅(n)
  − 254016 Σ_{0<k<n} σ₅(k) σ₅(n−k), which is a linear rearrangement of the σ-formula.

  The lattice meaning of a(n) (M5) is NOT proved here.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechCoeff
import Mathlib.NumberTheory.ModularForms.LevelOne.GradedRing

open UpperHalfPlane ModularForm ModularFormClass MatrixGroups EisensteinSeries
open ArithmeticFunction Finset

namespace FrustratedOptimality.Leech

/-- Ramanujan's τ: the n-th q-expansion coefficient (at width 1) of the discriminant Δ. -/
noncomputable def tau (n : ℕ) : ℂ := (qExpansion 1 CuspForm.discriminant).coeff n

/-- The normalised Eisenstein series of weight 12. -/
noncomputable abbrev E₁₂ : ModularForm 𝒮ℒ 12 := E (by norm_num : 3 ≤ 12)

/-- The convolution Σ_{0<k<n} σ₅(k) σ₅(n−k) (the same sum as in `a3`). -/
def conv5 (n : ℕ) : ℕ := ∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k)

theorem bernoulli_twelve : bernoulli 12 = -691 / 2730 := by decide +kernel

theorem E₁₂_qExpansion_coeff {m : ℕ} (hm : m ≠ 0) :
    (qExpansion 1 E₁₂).coeff m = 65520 / 691 * (sigma 11 m : ℂ) := by
  rw [E_qExpansion_coeff _ ⟨6, rfl⟩, bernoulli_twelve]
  simp only [hm, ↓reduceIte]
  norm_num

theorem E₆_qExpansion_coeff (m : ℕ) :
    (qExpansion 1 E₆).coeff m = if m = 0 then 1 else -504 * (sigma 5 m : ℂ) := by
  rw [E_qExpansion_coeff _ ⟨3, rfl⟩, show bernoulli 6 = 1 / 42 by decide +kernel]
  split_ifs <;> norm_num

/-- Coefficient n ≥ 1 of the q-expansion of E₆²: −1008 σ₅(n) + 504² Σ_{0<k<n} σ₅(k) σ₅(n−k). -/
theorem E₆_sq_qExpansion_coeff {n : ℕ} (hn : 0 < n) :
    (qExpansion 1 E₆ * qExpansion 1 E₆).coeff n =
      -1008 * (sigma 5 n : ℂ) + 254016 * (conv5 n : ℂ) := by
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
  have hI : (conv5 (m + 1) : ℂ) =
      ∑ k ∈ range m, (sigma 5 (k + 1) : ℂ) * (sigma 5 (m - k) : ℂ) := by
    rw [conv5, ← Finset.Ico_add_one_left_eq_Ioo, Finset.sum_Ico_eq_sum_range]
    push_cast
    refine sum_congr rfl fun k hk => ?_
    rw [show 0 + 1 + k = k + 1 by ring, show m + 1 - (k + 1) = m - k by omega]
  rw [PowerSeries.coeff_mul,
    Finset.Nat.sum_antidiagonal_eq_sum_range_succ (fun i j =>
      (qExpansion 1 E₆).coeff i * (qExpansion 1 E₆).coeff j),
    sum_range_succ, sum_range_succ', hI]
  have hmid : ∑ k ∈ range m, (qExpansion 1 E₆).coeff (k + 1) *
      (qExpansion 1 E₆).coeff (m + 1 - (k + 1)) =
      ∑ k ∈ range m, 254016 * ((sigma 5 (k + 1) : ℂ) * (sigma 5 (m - k) : ℂ)) := by
    refine sum_congr rfl fun k hk => ?_
    rw [mem_range] at hk
    rw [E₆_qExpansion_coeff, E₆_qExpansion_coeff, show m + 1 - (k + 1) = m - k by omega]
    simp only [show k + 1 ≠ 0 by omega, show m - k ≠ 0 by omega, ↓reduceIte]
    ring
  rw [hmid, ← mul_sum, E₆_qExpansion_coeff, E₆_qExpansion_coeff, E₆_qExpansion_coeff,
    E₆_qExpansion_coeff]
  simp only [Nat.sub_self, Nat.sub_zero, Nat.add_one_ne_zero, ↓reduceIte]
  ring

/-- The weight-12 form E₁₂ − E₆². -/
noncomputable def E₁₂SubE₆SqForm : ModularForm 𝒮ℒ 12 :=
  E₁₂ - ModularForm.mcast (by decide) (E₆.pow 2)

theorem E₁₂SubE₆SqForm_qExpansion_eq :
    qExpansion 1 E₁₂SubE₆SqForm = qExpansion 1 E₁₂ - qExpansion 1 E₆ * qExpansion 1 E₆ := by
  simp only [E₁₂SubE₆SqForm, ModularForm.qExpansion_sub one_pos one_mem_strictPeriods_SL,
    FunLike.coe_sub, coe_mcast, ModularForm.qExpansion_pow one_pos one_mem_strictPeriods_SL]
  ring

theorem E₁₂SubE₆SqForm_qExpansion_coeff {n : ℕ} (hn : 0 < n) :
    (qExpansion 1 E₁₂SubE₆SqForm).coeff n =
      65520 / 691 * (sigma 11 n : ℂ) + 1008 * (sigma 5 n : ℂ) - 254016 * (conv5 n : ℂ) := by
  rw [E₁₂SubE₆SqForm_qExpansion_eq, map_sub, E₁₂_qExpansion_coeff (by omega),
    E₆_sq_qExpansion_coeff hn]
  ring

theorem E₁₂SubE₆SqForm_isCuspForm : IsCuspForm E₁₂SubE₆SqForm := by
  rw [isCuspForm_iff_coeffZero_eq_zero, E₁₂SubE₆SqForm_qExpansion_eq, map_sub,
    PowerSeries.coeff_mul, Finset.Nat.antidiagonal_zero, sum_singleton,
    E_qExpansion_coeff_zero _ ⟨6, rfl⟩, E_qExpansion_coeff_zero _ ⟨3, rfl⟩]
  norm_num

/-- **E₁₂ − E₆² = (762048/691) Δ**, on q-expansions. -/
theorem E₁₂SubE₆SqForm_qExpansion_eq_smul :
    qExpansion 1 E₁₂SubE₆SqForm = (762048 / 691 : ℂ) • qExpansion 1 CuspForm.discriminant := by
  obtain ⟨g, hg⟩ := E₁₂SubE₆SqForm_isCuspForm
  obtain ⟨c, hc⟩ := CuspForm.exists_smul_discriminant_of_weight_eq_twelve g
  have hgE : (g : ℍ → ℂ) = E₁₂SubE₆SqForm := congrArg DFunLike.coe hg
  have hcΔ : (c • CuspForm.discriminant : ℍ → ℂ) = g := by
    rw [← hc, FunLike.coe_smul]
  have hgΔ := ModularForm.qExpansion_smul one_pos one_mem_strictPeriods_SL c
    CuspForm.discriminant
  rw [hcΔ, hgE] at hgΔ
  have hc_eq : c = 762048 / 691 := by
    have h1 := congr_arg (·.coeff 1) hgΔ
    simp only [PowerSeries.coeff_smul, smul_eq_mul] at h1
    rw [E₁₂SubE₆SqForm_qExpansion_coeff one_pos, CuspForm.coe_discriminant,
      discriminant_qExpansion_coeff_one] at h1
    have hs : conv5 1 = 0 := by decide
    rw [hs] at h1
    simp only [sigma_apply, Nat.divisors_one, sum_singleton, one_pow] at h1
    norm_num at h1
    linear_combination -h1
  rw [hgΔ, hc_eq]

/-- Coefficientwise: (762048/691) τ(n) = (65520/691) σ₁₁(n) + 1008 σ₅(n) − 254016 conv5(n), n ≥ 1. -/
theorem tau_formula {n : ℕ} (hn : 0 < n) :
    (762048 / 691 : ℂ) * tau n =
      65520 / 691 * (sigma 11 n : ℂ) + 1008 * (sigma 5 n : ℂ) - 254016 * (conv5 n : ℂ) := by
  have h := congr_arg (·.coeff n) E₁₂SubE₆SqForm_qExpansion_eq_smul
  simp only [PowerSeries.coeff_smul, smul_eq_mul] at h
  rw [E₁₂SubE₆SqForm_qExpansion_coeff hn] at h
  rw [tau, ← h]

/-- **M1b.** 691 a(n) = 65520 (σ₁₁(n) − τ(n)) for n ≥ 1. -/
theorem leechCoeff_eq_sigma_sub_tau {n : ℕ} (hn : 0 < n) :
    (691 : ℂ) * leechCoeff n = 65520 * ((sigma 11 n : ℂ) - tau n) := by
  have h := tau_formula hn
  have ha : (a3 n : ℂ) = 260 * ((sigma 11 n : ℂ) - (sigma 5 n : ℂ)) + 65520 * (conv5 n : ℂ) := by
    rw [a3, Nat.cast_add, Nat.cast_mul, Nat.cast_sub (sigma_five_le_sigma_eleven n), conv5]
    push_cast
    ring
  rw [leechCoeff, ha]
  linear_combination (65520 * 691 / 762048 : ℂ) * h

theorem tau_one : tau 1 = 1 := by
  rw [tau, CuspForm.coe_discriminant, discriminant_qExpansion_coeff_one]

theorem tau_two : tau 2 = -24 := by
  have h := tau_formula (n := 2) (by norm_num)
  have h11 : sigma 11 2 = 2049 := by decide
  have h5 : sigma 5 2 = 33 := by decide
  have hc : conv5 2 = 1 := by decide
  rw [h11, h5, hc] at h
  push_cast at h
  linear_combination (691 / 762048 : ℂ) * h

theorem tau_three : tau 3 = 252 := by
  have h := tau_formula (n := 3) (by norm_num)
  have h11 : sigma 11 3 = 177148 := by decide +kernel
  have h5 : sigma 5 3 = 244 := by decide
  have hc : conv5 3 = 66 := by decide +kernel
  rw [h11, h5, hc] at h
  push_cast at h
  linear_combination (691 / 762048 : ℂ) * h

end FrustratedOptimality.Leech
