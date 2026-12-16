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

/-! ### M2a: no zero in Re s ≥ 14 -/

/-- The comparison weights: b(n) = a(n) (2/n)¹⁴ for n ≥ 3, and 0 for n ≤ 2. -/
noncomputable def bw (n : ℕ) : ℝ := if n ≤ 2 then 0 else (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 14

theorem bw_nonneg (n : ℕ) : 0 ≤ bw n := by
  unfold bw
  split_ifs
  · exact le_rfl
  · positivity

theorem bw_finite : ∑ n ∈ range 11, bw n ≤ 112624 := by
  obtain ⟨h4, h5, h6, h7, h8, h9, h10⟩ := a3_four_to_ten
  have h3 := a3_small.2.2
  simp only [sum_range_succ, range_zero, sum_empty, bw]
  norm_num [h3, h4, h5, h6, h7, h8, h9, h10]

theorem bw_tail_le (n : ℕ) (hn : 3 ≤ n) : bw n ≤ 259 * 2 ^ 14 / (n : ℝ) ^ 3 := by
  have hn' : ¬ n ≤ 2 := by omega
  have hpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  unfold bw
  simp only [hn', ↓reduceIte]
  have ha : (a3 n : ℝ) / 3 ≤ 259 * (n : ℝ) ^ 11 := by
    have := a3_le n
    linarith
  calc (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 14 ≤ 259 * (n : ℝ) ^ 11 * (2 / (n : ℝ)) ^ 14 := by
        gcongr
    _ = 259 * 2 ^ 14 / (n : ℝ) ^ 3 := by
        field_simp

/-- Telescoping: Σ_{k<N} 1/(k+11)³ ≤ 1/110 − 1/(11(N+10)). -/
theorem cube_tail (N : ℕ) :
    ∑ k ∈ range N, 1 / ((k : ℝ) + 11) ^ 3 ≤ 1 / 110 - 1 / (11 * ((N : ℝ) + 10)) := by
  induction N with
  | zero => norm_num
  | succ N ih =>
    rw [sum_range_succ]
    have hN : (0 : ℝ) ≤ N := by positivity
    have step : 1 / ((N : ℝ) + 11) ^ 3 ≤
        1 / (11 * ((N : ℝ) + 10)) - 1 / (11 * (((N + 1 : ℕ) : ℝ) + 10)) := by
      push_cast
      rw [div_sub_div _ _ (by positivity) (by positivity), div_le_div_iff₀ (by positivity)
        (by positivity)]
      nlinarith [mul_nonneg hN hN, mul_nonneg (mul_nonneg hN hN) hN,
        mul_nonneg (mul_nonneg hN hN) (mul_nonneg hN hN)]
    linarith

theorem bw_partial (N : ℕ) : ∑ n ∈ range N, bw n ≤ 112624 + 259 * 2 ^ 14 / 110 := by
  calc ∑ n ∈ range N, bw n ≤ ∑ n ∈ range (11 + N), bw n := by
        apply sum_le_sum_of_subset_of_nonneg
        · exact range_subset_range.mpr (by omega)
        · intros
          exact bw_nonneg _
    _ = ∑ n ∈ range 11, bw n + ∑ k ∈ range N, bw (11 + k) := sum_range_add _ _ _
    _ ≤ 112624 + ∑ k ∈ range N, 259 * 2 ^ 14 * (1 / ((k : ℝ) + 11) ^ 3) := by
        gcongr with k hk
        · exact bw_finite
        · calc bw (11 + k) ≤ 259 * 2 ^ 14 / ((11 + k : ℕ) : ℝ) ^ 3 := bw_tail_le _ (by omega)
            _ = 259 * 2 ^ 14 * (1 / ((k : ℝ) + 11) ^ 3) := by
                push_cast
                ring
    _ = 112624 + 259 * 2 ^ 14 * ∑ k ∈ range N, 1 / ((k : ℝ) + 11) ^ 3 := by rw [mul_sum]
    _ ≤ 112624 + 259 * 2 ^ 14 * (1 / 110) := by
        gcongr
        have := cube_tail N
        have : (0 : ℝ) ≤ 1 / (11 * ((N : ℝ) + 10)) := by positivity
        linarith
    _ = 112624 + 259 * 2 ^ 14 / 110 := by ring

/-- Each term with n ≠ 2, weighted by 2^σ, is bounded by bw n when σ ≥ 14. -/
theorem norm_term_le_bw {s : ℂ} (hs : 14 ≤ s.re) (n : ℕ) (hn2 : n ≠ 2) :
    ‖term leechCoeff s n‖ ≤ bw n / (2 : ℝ) ^ s.re := by
  have h2pos : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  rw [norm_term_eq]
  split_ifs with hn0
  · exact div_nonneg (bw_nonneg n) h2pos.le
  · rw [norm_leechCoeff]
    rcases (by omega : n = 1 ∨ 3 ≤ n) with rfl | hn3
    · rw [a3_small.1]
      simp only [Nat.cast_zero, zero_div]
      exact div_nonneg (bw_nonneg 1) h2pos.le
    · have hbw : bw n = (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 14 := by
        unfold bw
        simp only [show ¬ n ≤ 2 by omega, ↓reduceIte]
      rw [hbw]
      have hnpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
      have hx0 : (0 : ℝ) < 2 / (n : ℝ) := by positivity
      have hx1 : 2 / (n : ℝ) ≤ 1 := by
        rw [div_le_one hnpos]
        exact_mod_cast (by omega : 2 ≤ n)
      have hmono : (2 / (n : ℝ)) ^ s.re ≤ (2 / (n : ℝ)) ^ (14 : ℝ) :=
        Real.rpow_le_rpow_of_exponent_ge hx0 hx1 hs
      rw [show (14 : ℝ) = ((14 : ℕ) : ℝ) by norm_num, Real.rpow_natCast,
        Real.div_rpow (by norm_num) hnpos.le] at hmono
      have hnσ : (0 : ℝ) < (n : ℝ) ^ s.re := by positivity
      have ha : (0 : ℝ) ≤ (a3 n : ℝ) / 3 := by positivity
      rw [div_le_div_iff₀ hnσ h2pos]
      rw [div_le_iff₀ hnσ] at hmono
      calc (a3 n : ℝ) / 3 * (2 : ℝ) ^ s.re
          ≤ (a3 n : ℝ) / 3 * ((2 / (n : ℝ)) ^ 14 * (n : ℝ) ^ s.re) := by gcongr
        _ = (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 14 * (n : ℝ) ^ s.re := by ring

/-- **M2a.** The Dirichlet series Σ a(n) n^{-s} (σ-formula coefficients) has no zero in
Re s ≥ 14. It converges absolutely there (`leechCoeff_LSeriesSummable`), so the statement is
not a junk-value artefact. -/
theorem leech_LSeries_ne_zero_of_fourteen_le_re {s : ℂ} (hs : 14 ≤ s.re) :
    LSeries leechCoeff s ≠ 0 := by
  have hsum : LSeriesSummable leechCoeff s := leechCoeff_LSeriesSummable (by linarith)
  set r : ℕ → ℂ := fun n => if n = 2 then 0 else term leechCoeff s n with hr
  have hsplit : LSeries leechCoeff s = term leechCoeff s 2 + ∑' n, r n :=
    hsum.tsum_eq_add_tsum_ite 2
  have h2pos : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  set C : ℝ := 112624 + 259 * 2 ^ 14 / 110 with hC
  have hr_le : ∀ n, ‖r n‖ ≤ bw n / (2 : ℝ) ^ s.re := by
    intro n
    by_cases h : n = 2
    · simp only [hr, h, ↓reduceIte, norm_zero]
      exact div_nonneg (bw_nonneg _) h2pos.le
    · simp only [hr, h, ↓reduceIte]
      exact norm_term_le_bw hs n h
  have hpart : ∀ N, ∑ n ∈ range N, ‖r n‖ ≤ C / (2 : ℝ) ^ s.re := by
    intro N
    calc ∑ n ∈ range N, ‖r n‖ ≤ ∑ n ∈ range N, bw n / (2 : ℝ) ^ s.re :=
          sum_le_sum fun n _ => hr_le n
      _ = (∑ n ∈ range N, bw n) / (2 : ℝ) ^ s.re := by simp_rw [div_eq_mul_inv, ← Finset.sum_mul]
      _ ≤ C / (2 : ℝ) ^ s.re := by
          gcongr
          exact bw_partial N
  have hnorm_sum : Summable fun n => ‖r n‖ :=
    summable_of_sum_range_le (fun n => norm_nonneg _) hpart
  have htail : ‖∑' n, r n‖ ≤ C / (2 : ℝ) ^ s.re :=
    (norm_tsum_le_tsum_norm hnorm_sum).trans
      (Real.tsum_le_of_sum_range_le (fun n => norm_nonneg _) hpart)
  have hterm2 : ‖term leechCoeff s 2‖ = 196560 / (2 : ℝ) ^ s.re := by
    rw [norm_term_eq, leechCoeff_small.2.1]
    norm_num
  intro hzero
  rw [hzero] at hsplit
  have heq : term leechCoeff s 2 = -∑' n, r n := by
    linear_combination hsplit.symm
  have : 196560 / (2 : ℝ) ^ s.re ≤ C / (2 : ℝ) ^ s.re := by
    rw [← hterm2, heq, norm_neg]
    exact htail
  rw [div_le_div_iff_of_pos_right h2pos, hC] at this
  norm_num at this

end FrustratedOptimality.Leech
