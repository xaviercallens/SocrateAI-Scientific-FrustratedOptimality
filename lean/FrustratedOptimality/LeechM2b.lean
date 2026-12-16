/-
  LeechM2b.lean — Leech track, milestone M2b of `lean/ROADMAP_LEECH.md` (section 3).

  The Dirichlet series Σ a(n) n^{-s} (a(n) = `leechCoeff n`, σ-formula of `LeechCoeff.lean`) has
  no zero in Re s ≥ 27/2. Same method as M2a (`leech_LSeries_ne_zero_of_fourteen_le_re`):
  ‖Z(s)‖ ≥ 2^{-σ} (196560 − Σ_{n≥3} a(n)(2/n)^σ), with (2/n)^σ ≤ (2/n)^{13}·√(2/n) for σ ≥ 27/2.
  √(2/n) is bounded by rationals rtNum n / 10⁵ (n ≤ 40, rounded up) and by √(2/41) ≤ 0.22087
  for n > 40. Finite part n = 3..40 ≤ 178038 (exact values of a3), tail
  ≤ 259·2¹³·0.22087·Σ_{n>40} 1/n² ≤ 259·2¹³·0.22087/40 ≈ 11715.7; total ≈ 189753.7 < 196560.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechCoeff

open ArithmeticFunction Finset LSeries

namespace FrustratedOptimality.Leech

theorem a3_eleven_to_forty :
    a3 11 = 81158837760000 ∧
    a3 12 = 211458710998080 ∧
    a3 13 = 509793285980160 ∧
    a3 14 = 1152490759056000 ∧
    a3 15 = 2460499862446080 ∧
    a3 16 = 5006670270966000 ∧
    a3 17 = 9748893336698880 ∧
    a3 18 = 18290647983731760 ∧
    a3 19 = 33136502450688000 ∧
    a3 20 = 58285319565826080 ∧
    a3 21 = 99639558660096000 ∧
    a3 22 = 166294773820244160 ∧
    a3 23 = 271033693706280960 ∧
    a3 24 = 433067218018344000 ∧
    a3 25 = 678199093620572160 ∧
    a3 26 = 1044566102292804000 ∧
    a3 27 = 1581324352621977600 ∧
    a3 28 = 2360301864109338240 ∧
    a3 29 = 3470524130691072000 ∧
    a3 30 = 5041564935886926720 ∧
    a3 31 = 7227626959687680000 ∧
    a3 32 = 10253661345967319280 ∧
    a3 33 = 14377152692842168320 ∧
    a3 34 = 19975478374604844000 ∧
    a3 35 = 27464114019397386240 ∧
    a3 36 = 37459257538636206000 ∧
    a3 37 = 50609967833265684480 ∧
    a3 38 = 67896699808285857600 ∧
    a3 39 = 90308831953406976000 ∧
    a3 40 = 119368330226709127200 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- Rational upper bounds 10⁵·√(2/n), rounded up (n = 3..40); the n = 41 value for n > 40. -/
def rtNum : ℕ → ℕ
  | 3 => 81650
  | 4 => 70711
  | 5 => 63246
  | 6 => 57736
  | 7 => 53453
  | 8 => 50000
  | 9 => 47141
  | 10 => 44722
  | 11 => 42641
  | 12 => 40825
  | 13 => 39224
  | 14 => 37797
  | 15 => 36515
  | 16 => 35356
  | 17 => 34300
  | 18 => 33334
  | 19 => 32445
  | 20 => 31623
  | 21 => 30861
  | 22 => 30152
  | 23 => 29489
  | 24 => 28868
  | 25 => 28285
  | 26 => 27736
  | 27 => 27217
  | 28 => 26727
  | 29 => 26262
  | 30 => 25820
  | 31 => 25401
  | 32 => 25000
  | 33 => 24619
  | 34 => 24254
  | 35 => 23905
  | 36 => 23571
  | 37 => 23250
  | 38 => 22942
  | 39 => 22646
  | 40 => 22361
  | _ => 22087

/-- √(2/n) ≤ rr n for n ≥ 3. -/
noncomputable def rr (n : ℕ) : ℝ := (rtNum n : ℝ) / 100000

theorem rr_nonneg (n : ℕ) : 0 ≤ rr n := by unfold rr; positivity

theorem sqrt_le_rr {n : ℕ} (hn : 3 ≤ n) : Real.sqrt (2 / (n : ℝ)) ≤ rr n := by
  rw [Real.sqrt_le_left (rr_nonneg n)]
  by_cases h40 : n ≤ 40
  · interval_cases n <;> norm_num [rr, rtNum]
  · have hr : rr n = 22087 / 100000 := by
      unfold rr rtNum
      split <;> first | omega | norm_num
    rw [hr]
    have hn41 : (41 : ℝ) ≤ n := by exact_mod_cast (by omega : 41 ≤ n)
    calc 2 / (n : ℝ) ≤ 2 / 41 := by gcongr
      _ ≤ (22087 / 100000 : ℝ) ^ 2 := by norm_num

/-- Comparison weights: b(n) = a(n) (2/n)¹³ rr(n) for n ≥ 3, and 0 for n ≤ 2. -/
noncomputable def bw2 (n : ℕ) : ℝ :=
  if n ≤ 2 then 0 else (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 13 * rr n

theorem bw2_nonneg (n : ℕ) : 0 ≤ bw2 n := by
  unfold bw2
  split_ifs
  · exact le_rfl
  · have := rr_nonneg n
    positivity

theorem bw2_finite : ∑ n ∈ range 41, bw2 n ≤ 178038 := by
  obtain ⟨h4, h5, h6, h7, h8, h9, h10⟩ := a3_four_to_ten
  have h3 := a3_small.2.2
  obtain ⟨h11, h12, h13, h14, h15, h16, h17, h18, h19, h20, h21, h22, h23, h24, h25, h26, h27, h28,
    h29, h30, h31, h32, h33, h34, h35, h36, h37, h38, h39, h40⟩ := a3_eleven_to_forty
  simp only [sum_range_succ, range_zero, sum_empty, bw2, rr]
  norm_num [rtNum, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12, h13, h14, h15, h16, h17, h18, h19,
    h20, h21, h22, h23, h24, h25, h26, h27, h28, h29, h30, h31, h32, h33, h34, h35, h36, h37, h38,
    h39, h40]

theorem bw2_tail_le (n : ℕ) (hn : 41 ≤ n) :
    bw2 n ≤ 259 * 2 ^ 13 * (22087 / 100000) / (n : ℝ) ^ 2 := by
  have hn' : ¬ n ≤ 2 := by omega
  have hpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
  have hr : rr n = 22087 / 100000 := by
    unfold rr rtNum
    split <;> first | omega | norm_num
  unfold bw2
  simp only [hn', ↓reduceIte, hr]
  have ha : (a3 n : ℝ) / 3 ≤ 259 * (n : ℝ) ^ 11 := by
    have := a3_le n
    linarith
  calc (a3 n : ℝ) / 3 * (2 / (n : ℝ)) ^ 13 * (22087 / 100000)
      ≤ 259 * (n : ℝ) ^ 11 * (2 / (n : ℝ)) ^ 13 * (22087 / 100000) := by gcongr
    _ = 259 * 2 ^ 13 * (22087 / 100000) / (n : ℝ) ^ 2 := by
        field_simp

/-- Telescoping: Σ_{k<N} 1/(k+41)² ≤ 1/40 − 1/(N+40). -/
theorem sq_tail (N : ℕ) :
    ∑ k ∈ range N, 1 / ((k : ℝ) + 41) ^ 2 ≤ 1 / 40 - 1 / ((N : ℝ) + 40) := by
  induction N with
  | zero => norm_num
  | succ N ih =>
    rw [sum_range_succ]
    have hN : (0 : ℝ) ≤ N := by positivity
    have step : 1 / ((N : ℝ) + 41) ^ 2 ≤ 1 / ((N : ℝ) + 40) - 1 / (((N + 1 : ℕ) : ℝ) + 40) := by
      push_cast
      rw [div_sub_div _ _ (by positivity) (by positivity), div_le_div_iff₀ (by positivity)
        (by positivity)]
      nlinarith [mul_nonneg hN hN]
    linarith

theorem bw2_partial (N : ℕ) :
    ∑ n ∈ range N, bw2 n ≤ 178038 + 259 * 2 ^ 13 * (22087 / 100000) / 40 := by
  calc ∑ n ∈ range N, bw2 n ≤ ∑ n ∈ range (41 + N), bw2 n := by
        apply sum_le_sum_of_subset_of_nonneg
        · exact range_subset_range.mpr (by omega)
        · intros
          exact bw2_nonneg _
    _ = ∑ n ∈ range 41, bw2 n + ∑ k ∈ range N, bw2 (41 + k) := sum_range_add _ _ _
    _ ≤ 178038 + ∑ k ∈ range N, 259 * 2 ^ 13 * (22087 / 100000) * (1 / ((k : ℝ) + 41) ^ 2) := by
        gcongr with k hk
        · exact bw2_finite
        · calc bw2 (41 + k) ≤ 259 * 2 ^ 13 * (22087 / 100000) / ((41 + k : ℕ) : ℝ) ^ 2 :=
                bw2_tail_le _ (by omega)
            _ = 259 * 2 ^ 13 * (22087 / 100000) * (1 / ((k : ℝ) + 41) ^ 2) := by
                push_cast
                ring
    _ = 178038 + 259 * 2 ^ 13 * (22087 / 100000) * ∑ k ∈ range N, 1 / ((k : ℝ) + 41) ^ 2 := by
        rw [mul_sum]
    _ ≤ 178038 + 259 * 2 ^ 13 * (22087 / 100000) * (1 / 40) := by
        gcongr
        have := sq_tail N
        have : (0 : ℝ) ≤ 1 / ((N : ℝ) + 40) := by positivity
        linarith
    _ = 178038 + 259 * 2 ^ 13 * (22087 / 100000) / 40 := by ring

/-- Each term with n ≠ 2, weighted by 2^σ, is bounded by bw2 n when σ ≥ 27/2. -/
theorem norm_term_le_bw2 {s : ℂ} (hs : 27 / 2 ≤ s.re) (n : ℕ) (hn2 : n ≠ 2) :
    ‖term leechCoeff s n‖ ≤ bw2 n / (2 : ℝ) ^ s.re := by
  have h2pos : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  rw [norm_term_eq]
  split_ifs with hn0
  · exact div_nonneg (bw2_nonneg n) h2pos.le
  · rw [norm_leechCoeff]
    rcases (by omega : n = 1 ∨ 3 ≤ n) with rfl | hn3
    · rw [a3_small.1]
      simp only [Nat.cast_zero, zero_div]
      exact div_nonneg (bw2_nonneg 1) h2pos.le
    · have hbw : bw2 n = (a3 n : ℝ) / 3 * ((2 / (n : ℝ)) ^ 13 * rr n) := by
        unfold bw2
        simp only [show ¬ n ≤ 2 by omega, ↓reduceIte]
        ring
      rw [hbw]
      have hnpos : (0 : ℝ) < n := by exact_mod_cast (by omega : 0 < n)
      have hx0 : (0 : ℝ) < 2 / (n : ℝ) := by positivity
      have hx1 : 2 / (n : ℝ) ≤ 1 := by
        rw [div_le_one hnpos]
        exact_mod_cast (by omega : 2 ≤ n)
      have hmono : (2 / (n : ℝ)) ^ s.re ≤ (2 / (n : ℝ)) ^ ((27 : ℝ) / 2) :=
        Real.rpow_le_rpow_of_exponent_ge hx0 hx1 hs
      have hsplit : (2 / (n : ℝ)) ^ ((27 : ℝ) / 2) = (2 / (n : ℝ)) ^ 13 * Real.sqrt (2 / (n : ℝ)) := by
        rw [Real.sqrt_eq_rpow, show (27 : ℝ) / 2 = ((13 : ℕ) : ℝ) + 1 / 2 by norm_num,
          Real.rpow_add hx0, Real.rpow_natCast]
      have hsq := sqrt_le_rr hn3
      have hmono' : (2 / (n : ℝ)) ^ s.re ≤ (2 / (n : ℝ)) ^ 13 * rr n := by
        rw [hsplit] at hmono
        exact hmono.trans (by gcongr)
      rw [Real.div_rpow (by norm_num) hnpos.le] at hmono'
      have hnσ : (0 : ℝ) < (n : ℝ) ^ s.re := by positivity
      have ha : (0 : ℝ) ≤ (a3 n : ℝ) / 3 := by positivity
      rw [div_le_div_iff₀ hnσ h2pos]
      rw [div_le_iff₀ hnσ] at hmono'
      calc (a3 n : ℝ) / 3 * (2 : ℝ) ^ s.re
          ≤ (a3 n : ℝ) / 3 * ((2 / (n : ℝ)) ^ 13 * rr n * (n : ℝ) ^ s.re) := by gcongr
        _ = (a3 n : ℝ) / 3 * ((2 / (n : ℝ)) ^ 13 * rr n) * (n : ℝ) ^ s.re := by ring

/-- **M2b.** The Dirichlet series Σ a(n) n^{-s} (σ-formula coefficients) has no zero in
Re s ≥ 27/2. It converges absolutely there (`leechCoeff_LSeriesSummable`), so the statement is
not a junk-value artefact. -/
theorem leech_LSeries_ne_zero_of_twentyseven_halves_le_re {s : ℂ} (hs : 27 / 2 ≤ s.re) :
    LSeries leechCoeff s ≠ 0 := by
  have hsum : LSeriesSummable leechCoeff s := leechCoeff_LSeriesSummable (by linarith)
  set r : ℕ → ℂ := fun n => if n = 2 then 0 else term leechCoeff s n with hr
  have hsplit : LSeries leechCoeff s = term leechCoeff s 2 + ∑' n, r n :=
    hsum.tsum_eq_add_tsum_ite 2
  have h2pos : (0 : ℝ) < (2 : ℝ) ^ s.re := by positivity
  set C : ℝ := 178038 + 259 * 2 ^ 13 * (22087 / 100000) / 40 with hC
  have hr_le : ∀ n, ‖r n‖ ≤ bw2 n / (2 : ℝ) ^ s.re := by
    intro n
    by_cases h : n = 2
    · simp only [hr, h, ↓reduceIte, norm_zero]
      exact div_nonneg (bw2_nonneg _) h2pos.le
    · simp only [hr, h, ↓reduceIte]
      exact norm_term_le_bw2 hs n h
  have hpart : ∀ N, ∑ n ∈ range N, ‖r n‖ ≤ C / (2 : ℝ) ^ s.re := by
    intro N
    calc ∑ n ∈ range N, ‖r n‖ ≤ ∑ n ∈ range N, bw2 n / (2 : ℝ) ^ s.re :=
          sum_le_sum fun n _ => hr_le n
      _ = (∑ n ∈ range N, bw2 n) / (2 : ℝ) ^ s.re := by
          simp_rw [div_eq_mul_inv, ← Finset.sum_mul]
      _ ≤ C / (2 : ℝ) ^ s.re := by
          gcongr
          exact bw2_partial N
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
