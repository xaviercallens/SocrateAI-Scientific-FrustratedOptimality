-- Append to the concatenation of computations/formal/cp409/CubicCoveringArithmetic.lean and EndpointHeightBudget.lean (see README.md).

/-! Non-vacuity witnesses (independent addition, not part of the upstream file): each main theorem is applied to
explicit values, so its hypotheses are jointly satisfiable. -/
namespace CP409Witness
open CP409Covering CP409

/-- s = 2^(1/3) exists: the recurring hypotheses `0 < s`, `s^3 = 2` are satisfiable. -/
theorem cube_root_two : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 := by
  refine ⟨(2 : ℝ) ^ ((1 : ℝ) / 3), by positivity, ?_⟩
  rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num

example : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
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

example : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := endpoint_height_budget 1 one_pos (p := 1) (q := 9) (c := 1) (W := 1) (K := 1) (v := 1) (h := 0)
    (R := Real.log 9) one_pos (by norm_num) one_pos one_pos one_pos one_pos (by norm_num) (by norm_num)
    (by norm_num) (by norm_num)
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

example : ((1:ℝ) / ((1:ℝ) + 1)) * 0 < Real.log 9 := by
  have := two_prime_log_budget 1 one_pos (p := 1) (q := 9) (K := 1) (v := 1) (h := 0) (R := Real.log 9)
    (by norm_num) one_pos (by norm_num)
    (by simp; exact Real.log_pos (by norm_num))
    (by simp; exact Real.log_nonneg (by norm_num))
    (by simp; nlinarith [Real.log_nonneg (show (1:ℝ) ≤ 9 by norm_num)])
  simpa using this

end CP409Witness
#print axioms CP409Witness.cube_root_two
#print axioms CP409Witness.all_signs_instance
#print axioms CP409Witness.coordinate_large_instance
#print axioms CP409Witness.strict_cancel_instance
