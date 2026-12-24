-- Assembled after computations/formal/cp409/CubicCoveringArithmetic.lean and EndpointHeightBudget.lean, with their imports
-- hoisted, by assemble.sh (see README.md). A plain concatenation does not compile: imports must come first.

/-! Non-vacuity witnesses (independent addition, not part of the upstream file): each main theorem is applied to
explicit values, so its hypotheses are jointly satisfiable. -/
namespace CP409Witness
open CP409Covering CP409

/-- s = 2^(1/3) exists: the recurring hypotheses `0 < s`, `s^3 = 2` are satisfiable. -/
theorem cube_root_two : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 := by
  refine ⟨(2 : ℝ) ^ ((1 : ℝ) / 3), by positivity, ?_⟩
  rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num

/-- `cube_root_lower_rational` applied to b = s = 2^(1/3). -/
theorem cube_root_lower_instance : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 ∧ (1259 / 1000 : ℝ) ≤ s := by
  obtain ⟨s, hs, h⟩ := cube_root_two
  exact ⟨s, hs, h, cube_root_lower_rational s s hs h le_rfl⟩

theorem sum_cubed_instance : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
  sum_cubed_lt_480 1 (1259/1000) 5 le_rfl (by norm_num) (by norm_num) (by norm_num) le_rfl

theorem all_signs_instance : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 ∧
    ∃ e : ℝ, (e = 1 ∨ e = -1) ∧
      |(1:ℝ) - e*1| * |(1:ℝ) - e*1| * |(1:ℝ) - e*1| < 1 := by
  obtain ⟨s, hs, h⟩ := cube_root_two
  have h1 : 1 < s := by nlinarith [sq_nonneg (s - 1), sq_nonneg s]
  refine ⟨s, hs, h, all_signs_cancel s (fun _ => 1) (fun _ => 1) hs h
    (fun _ => by simpa using h1) (fun _ => by simpa using h1) (by norm_num) (by norm_num)⟩

theorem coordinate_large_instance : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 ∧ s / 2 < |(1:ℝ)| := by
  obtain ⟨s, hs, h⟩ := cube_root_two
  have h1 : 1 < s := by nlinarith [sq_nonneg (s - 1), sq_nonneg s]
  exact ⟨s, hs, h, coordinate_large s 1 1 1 hs h (by simpa using h1) (by simpa using h1) (by norm_num)⟩

theorem strict_cancel_instance : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 ∧ (0:ℝ) * 0 * 0 < 1 := by
  obtain ⟨s, hs, h⟩ := cube_root_two
  have hc := (cube_half_cancel s hs h).1
  exact ⟨s, hs, h, strict_cancel_product s 0 0 0 hs h le_rfl le_rfl (by rw [hc]; positivity)
    (by rw [hc]; positivity) (by positivity)⟩

theorem endpoint_budget_instance : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := endpoint_height_budget 1 one_pos (p := 1) (q := 9) (c := 1) (W := 1) (K := 1) (v := 1) (h := 0)
    (R := Real.log 9) one_pos (by norm_num) one_pos one_pos one_pos one_pos (by norm_num) (by norm_num)
    (by norm_num) (by norm_num)
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

theorem two_prime_budget_instance : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := two_prime_log_budget 1 one_pos (p := 1) (q := 9) (K := 1) (v := 1) (h := 0) (R := Real.log 9)
    (by norm_num) one_pos (by norm_num)
    (by simp; exact Real.log_pos (by norm_num))
    (by simp; exact Real.log_nonneg (by norm_num))
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

/-- A witness of `endpoint_height_budget` in which the factor t/(t+1) matters (supplied by the second-family review):
t = 1, primes p = 2 and q = 11, K = c = W = 1, v = 15, h = (log 4500)/3, R = (2/3)(log 2 + log 11) = (log 484)/3.
Here R < h, and the theorem still gives (1/2) h < R. -/
theorem endpoint_budget_primes_instance :
    let h : ℝ := Real.log 4500 / 3
    let R : ℝ := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11)
    R < h ∧ ((1 : ℝ) / ((1 : ℝ) + 1)) * h < R := by
  dsimp
  refine ⟨?_, ?_⟩
  · have hlog484 : (2 / 3 : ℝ) * (Real.log 2 + Real.log 11) = Real.log 484 / 3 := by
      have h484 : (484 : ℝ) = 2 ^ (2 : ℕ) * 11 ^ (2 : ℕ) := by norm_num
      rw [h484, Real.log_mul (by norm_num) (by norm_num), Real.log_pow, Real.log_pow]
      norm_num
      ring
    rw [hlog484]
    have hlt : Real.log 484 < Real.log 4500 := Real.log_lt_log (by norm_num) (by norm_num)
    linarith
  · have hexp : Real.exp (3 * (Real.log 4500 / 3)) ≤ 20 * (15 : ℝ) ^ 2 := by
      have h3 : (3 : ℝ) * (Real.log 4500 / 3) = Real.log 4500 := by ring
      rw [h3, Real.exp_log (by norm_num)]
      norm_num
    simpa using endpoint_height_budget 1 one_pos (p := 2) (q := 11) (c := 1) (W := 1) (K := 1) (v := 15)
      (h := Real.log 4500 / 3) (R := (2 / 3 : ℝ) * (Real.log 2 + Real.log 11))
      (by norm_num) (by norm_num) one_pos one_pos one_pos (by norm_num)
      (by norm_num) (by norm_num) (by norm_num) hexp (by linarith)

/-- A witness of `endpoint_height_budget` with t > 1, primes and h > 0 (supplied by a second review run by the same second family):
t = 2, p = 2, q = 83, K = c = W = 1, v = 10, h = (log 2000)/3, R = log 166.
(80)^2 = 6400 < 83^2 = 6889; 10 < 2*83*2 = 332; exp(3h) = 2000 = 20*10^2. -/
theorem endpoint_budget_t2_instance : ((2:ℝ) / ((2:ℝ) + 1)) * (Real.log 2000 / 3) < Real.log 166 := by
  have h166 : Real.log 2 + Real.log 83 = Real.log 166 := by
    rw [← Real.log_mul (by norm_num) (by norm_num)]; norm_num
  have hexp : Real.exp (3 * (Real.log 2000 / 3)) ≤ 20 * (10 : ℝ) ^ 2 := by
    have hmul : (3 : ℝ) * (Real.log 2000 / 3) = Real.log 2000 := by ring
    rw [hmul, Real.exp_log (by norm_num)]
    norm_num
  have := endpoint_height_budget 2 (by norm_num) (p := 2) (q := 83) (c := 1) (W := 1) (K := 1) (v := 10)
    (h := Real.log 2000 / 3) (R := Real.log 166) (by norm_num) (by norm_num) one_pos one_pos one_pos (by norm_num)
    (by norm_num) (by norm_num) (by norm_num) hexp
    (by rw [h166]; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 166 by norm_num)])
  simpa using this

end CP409Witness
#print axioms CP409Witness.cube_root_two
#print axioms CP409Witness.cube_root_lower_instance
#print axioms CP409Witness.sum_cubed_instance
#print axioms CP409Witness.all_signs_instance
#print axioms CP409Witness.coordinate_large_instance
#print axioms CP409Witness.strict_cancel_instance
#print axioms CP409Witness.endpoint_budget_instance
#print axioms CP409Witness.two_prime_budget_instance
#print axioms CP409Witness.endpoint_budget_primes_instance
#print axioms CP409Witness.endpoint_budget_t2_instance
