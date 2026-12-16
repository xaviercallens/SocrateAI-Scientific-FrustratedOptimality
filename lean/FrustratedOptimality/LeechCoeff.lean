/-
  LeechCoeff.lean — Leech track, milestones M1 and M2a of `lean/ROADMAP_LEECH.md` (section 4).

  The Leech theta coefficients a(n) (n = |x|²/2) are given here by the σ-formula

      3·a(n) = 260 (σ₁₁(n) − σ₅(n)) + 65520 Σ_{0<k<n} σ₅(k) σ₅(n−k),

  which follows from E₁₂ − E₆² = (762048/691) Δ and equals (65520/691)(σ₁₁(n) − τ(n)).
  That identity (milestone M1b) and the lattice meaning (M5) are NOT proved here: every
  statement below is about the explicit Dirichlet series Σ a(n) n^{-s} with a(n) defined by
  the σ-formula.

  This file does not touch `LeechZeros.lean`. Replacing `LeechZeros.a` by `leechCoeff` is a
  statement change (human gate).

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import Mathlib.NumberTheory.LSeries.Basic
import Mathlib.NumberTheory.ArithmeticFunction.Misc
import Mathlib.Analysis.PSeries

open ArithmeticFunction Finset LSeries

namespace FrustratedOptimality.Leech

/-- Three times the Leech theta coefficient, by the σ-formula (natural numbers;
the truncated subtraction is harmless since `σ 5 n ≤ σ 11 n`, see below). -/
def a3 (n : ℕ) : ℕ :=
  260 * (sigma 11 n - sigma 5 n) + 65520 * ∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k)

/-- The Leech theta coefficient a(n) = a3(n)/3, as a complex number. -/
noncomputable def leechCoeff (n : ℕ) : ℂ := (a3 n : ℂ) / 3

/-! ### M1: small values -/

theorem a3_small : a3 1 = 0 ∧ a3 2 = 589680 ∧ a3 3 = 50319360 :=
  ⟨by decide, by decide +kernel, by decide +kernel⟩

/-- F1.0 control values a(1) = 0, a(2) = 196560, a(3) = 16773120. -/
theorem leechCoeff_small :
    leechCoeff 1 = 0 ∧ leechCoeff 2 = 196560 ∧ leechCoeff 3 = 16773120 := by
  obtain ⟨h1, h2, h3⟩ := a3_small
  refine ⟨?_, ?_, ?_⟩ <;> simp only [leechCoeff, h1, h2, h3] <;> norm_num

theorem a3_four_to_ten :
    a3 4 = 1194102000 ∧ a3 5 = 13888143360 ∧ a3 6 = 103252968000 ∧
    a3 7 = 562469806080 ∧ a3 8 = 2444639324400 ∧ a3 9 = 8926654464000 ∧
    a3 10 = 28459653899040 :=
  ⟨by decide +kernel, by decide +kernel, by decide +kernel, by decide +kernel,
    by decide +kernel, by decide +kernel, by decide +kernel⟩

/-! ### M1: positivity and reality -/

theorem sigma_five_le_sigma_eleven (n : ℕ) : sigma 5 n ≤ sigma 11 n := by
  rw [sigma_apply, sigma_apply]
  apply Finset.sum_le_sum
  intro d _
  rcases Nat.eq_zero_or_pos d with rfl | hd0
  · simp
  · exact Nat.pow_le_pow_right hd0 (by norm_num)

theorem leechCoeff_eq_ofReal (n : ℕ) : leechCoeff n = (((a3 n : ℝ) / 3 : ℝ) : ℂ) := by
  simp [leechCoeff]

theorem leechCoeff_im (n : ℕ) : (leechCoeff n).im = 0 := by
  rw [leechCoeff_eq_ofReal, Complex.ofReal_im]

theorem leechCoeff_re_nonneg (n : ℕ) : 0 ≤ (leechCoeff n).re := by
  rw [leechCoeff_eq_ofReal, Complex.ofReal_re]
  positivity

theorem norm_leechCoeff (n : ℕ) : ‖leechCoeff n‖ = (a3 n : ℝ) / 3 := by
  rw [leechCoeff_eq_ofReal, Complex.norm_real, Real.norm_of_nonneg (by positivity)]

/-! ### M1: the bound a(n) ≤ 259 n¹¹ -/

/-- σ_k(n) ≤ 2 n^k for k ≥ 2 (from Σ 1/d² ≤ 2). -/
theorem sigma_le_two_mul_pow {k : ℕ} (hk : 2 ≤ k) (n : ℕ) :
    (sigma k n : ℝ) ≤ 2 * (n : ℝ) ^ k := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · simp
  rw [sigma_apply, ← Nat.sum_div_divisors, Nat.cast_sum]
  have key : ∀ d ∈ n.divisors, (((n / d) ^ k : ℕ) : ℝ) ≤ (n : ℝ) ^ k * ((d : ℝ) ^ 2)⁻¹ := by
    intro d hd
    have hdn : d ∣ n := Nat.dvd_of_mem_divisors hd
    have hd1 : 1 ≤ d := Nat.pos_of_mem_divisors hd
    have hdR : (1 : ℝ) ≤ d := by exact_mod_cast hd1
    have hd0 : (d : ℝ) ≠ 0 := by positivity
    rw [Nat.cast_pow, Nat.cast_div hdn hd0, div_pow, div_eq_mul_inv]
    gcongr
  have hinv : ∑ d ∈ n.divisors, ((d : ℝ) ^ 2)⁻¹ ≤ 2 := by
    calc ∑ d ∈ n.divisors, ((d : ℝ) ^ 2)⁻¹ ≤ ∑ d ∈ Ioo 0 (n + 1), ((d : ℝ) ^ 2)⁻¹ := by
          apply sum_le_sum_of_subset_of_nonneg
          · intro d hd
            rw [mem_Ioo]
            exact ⟨Nat.pos_of_mem_divisors hd, Nat.lt_succ_of_le (Nat.divisor_le hd)⟩
          · intros
            positivity
      _ ≤ 2 / ((0 : ℕ) + 1 : ℝ) := sum_Ioo_inv_sq_le 0 (n + 1)
      _ = 2 := by norm_num
  calc ∑ d ∈ n.divisors, (((n / d) ^ k : ℕ) : ℝ)
      ≤ ∑ d ∈ n.divisors, (n : ℝ) ^ k * ((d : ℝ) ^ 2)⁻¹ := sum_le_sum key
    _ = (n : ℝ) ^ k * ∑ d ∈ n.divisors, ((d : ℝ) ^ 2)⁻¹ := by rw [mul_sum]
    _ ≤ (n : ℝ) ^ k * 2 := by gcongr
    _ = 2 * (n : ℝ) ^ k := mul_comm _ _

/-- The convolution term: Σ_{0<k<n} σ₅(k) σ₅(n−k) ≤ n¹¹ / 256. -/
theorem conv_le (n : ℕ) :
    ((∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k) : ℕ) : ℝ) ≤ (n : ℝ) ^ 11 / 256 := by
  have hterm : ∀ k ∈ Ioo 0 n,
      ((sigma 5 k * sigma 5 (n - k) : ℕ) : ℝ) ≤ (n : ℝ) ^ 10 / 256 := by
    intro k hk
    rw [mem_Ioo] at hk
    have hkn : k ≤ n := hk.2.le
    have h1 := sigma_le_two_mul_pow (by norm_num : 2 ≤ 5) k
    have h2 := sigma_le_two_mul_pow (by norm_num : 2 ≤ 5) (n - k)
    rw [Nat.cast_sub hkn] at h2
    have hk0 : (0 : ℝ) ≤ k := by positivity
    have hnk : (0 : ℝ) ≤ (n : ℝ) - k := by
      have : (k : ℝ) ≤ n := by exact_mod_cast hkn
      linarith
    have hprod : (k : ℝ) * ((n : ℝ) - k) ≤ (n : ℝ) ^ 2 / 4 := by
      nlinarith [sq_nonneg ((n : ℝ) - 2 * k)]
    have hp0 : 0 ≤ (k : ℝ) * ((n : ℝ) - k) := mul_nonneg hk0 hnk
    rw [Nat.cast_mul]
    calc (sigma 5 k : ℝ) * (sigma 5 (n - k) : ℝ)
        ≤ (2 * (k : ℝ) ^ 5) * (2 * ((n : ℝ) - k) ^ 5) := by
          apply mul_le_mul h1 h2 (by positivity) (by positivity)
      _ = 4 * ((k : ℝ) * ((n : ℝ) - k)) ^ 5 := by ring
      _ ≤ 4 * ((n : ℝ) ^ 2 / 4) ^ 5 := by gcongr
      _ = (n : ℝ) ^ 10 / 256 := by ring
  rw [Nat.cast_sum]
  calc ∑ k ∈ Ioo 0 n, ((sigma 5 k * sigma 5 (n - k) : ℕ) : ℝ)
      ≤ ∑ _k ∈ Ioo 0 n, (n : ℝ) ^ 10 / 256 := sum_le_sum hterm
    _ = ((Ioo 0 n).card : ℝ) * ((n : ℝ) ^ 10 / 256) := by rw [sum_const, nsmul_eq_mul]
    _ ≤ (n : ℝ) * ((n : ℝ) ^ 10 / 256) := by
        gcongr
        rw [Nat.card_Ioo]
        exact_mod_cast Nat.sub_le n 1
    _ = (n : ℝ) ^ 11 / 256 := by ring

theorem a3_le (n : ℕ) : (a3 n : ℝ) ≤ 777 * (n : ℝ) ^ 11 := by
  have hnat : a3 n ≤ 260 * sigma 11 n +
      65520 * ∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k) := by
    unfold a3
    have := Nat.sub_le (sigma 11 n) (sigma 5 n)
    omega
  have hR : (a3 n : ℝ) ≤ 260 * (sigma 11 n : ℝ) +
      65520 * ((∑ k ∈ Ioo 0 n, sigma 5 k * sigma 5 (n - k) : ℕ) : ℝ) := by
    exact_mod_cast hnat
  have h11 := sigma_le_two_mul_pow (by norm_num : 2 ≤ 11) n
  have hc := conv_le n
  have hn : (0 : ℝ) ≤ (n : ℝ) ^ 11 := by positivity
  linarith

/-- ‖a(n)‖ ≤ 259 n¹¹. -/
theorem norm_leechCoeff_le (n : ℕ) : ‖leechCoeff n‖ ≤ 259 * (n : ℝ) ^ 11 := by
  rw [norm_leechCoeff]
  have := a3_le n
  linarith

/-- The Dirichlet series Σ a(n) n^{-s} converges absolutely for Re s > 12
(needed so that statements `LSeries leechCoeff s = 0` are not vacuous, roadmap §0.2). -/
theorem leechCoeff_LSeriesSummable {s : ℂ} (hs : 12 < s.re) :
    LSeriesSummable leechCoeff s := by
  refine LSeriesSummable_of_le_const_mul_rpow (x := 12) hs ⟨259, fun n _ => ?_⟩
  rw [show (12 : ℝ) - 1 = ((11 : ℕ) : ℝ) by norm_num, Real.rpow_natCast]
  exact norm_leechCoeff_le n

end FrustratedOptimality.Leech
