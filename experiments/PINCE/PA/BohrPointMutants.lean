/-
Mutants of `Harmonic.BohrPoint.no_real_time` (lot PA of `prereg/PINCE`).  Each mutant statement is REFUTED here by an
explicit `t`, which is stronger than "the proof breaks".  Producer: Claude.  No tier set.
* M1: drop the condition on 3.   * M2: replace -1 by 1.   * M3: replace 3 by 4 = 2^2.
-/
import Mathlib
open Complex
namespace Harmonic.BohrPoint.Mutants

theorem half_turn : (2 : ℂ) ^ (-(I * ((Real.pi / Real.log 2 : ℝ) : ℂ))) = -1 := by
  have hl : (Real.log 2 : ℂ) ≠ 0 := by exact_mod_cast (Real.log_pos (by norm_num : (1:ℝ) < 2)).ne'
  have l2 : Complex.log 2 = (Real.log 2 : ℝ) := by rw [Complex.ofReal_log (by norm_num)]; norm_num
  have e : (Real.log 2 : ℂ) * -(I * ((Real.pi / Real.log 2 : ℝ) : ℂ)) = -(Real.pi * I) := by
    rw [Complex.ofReal_div]; field_simp
  rw [cpow_def_of_ne_zero (by norm_num), l2, e, exp_neg, exp_pi_mul_I]; norm_num

theorem M1_false : ¬ ¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = -1 := not_not.mpr ⟨_, half_turn⟩

theorem M2_false : ¬ ¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = 1 ∧ (3 : ℂ) ^ (-(I * t)) = 1 :=
  not_not.mpr ⟨0, by simp, by simp⟩

theorem M3_false : ¬ ¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = -1 ∧ (4 : ℂ) ^ (-(I * t)) = 1 := by
  refine not_not.mpr ⟨_, half_turn, ?_⟩
  have h4 : (4 : ℂ) = ((2 : ℝ) : ℂ) * ((2 : ℝ) : ℂ) := by norm_num
  rw [h4, mul_cpow_ofReal_nonneg (by norm_num) (by norm_num), Complex.ofReal_ofNat, half_turn]; norm_num

end Harmonic.BohrPoint.Mutants
#print axioms Harmonic.BohrPoint.Mutants.M1_false
#print axioms Harmonic.BohrPoint.Mutants.M2_false
#print axioms Harmonic.BohrPoint.Mutants.M3_false
