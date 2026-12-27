import Statements

namespace Article2Kneser.Mutant2
open Finset

-- Mutant 2: Wrong sign in FrustrationPythagoras remainder squared norm: w x * (1 + μ) instead of w x * (1 - μ).
def FrustrationPythagoras_Mutant : Prop :=
  ∀ (X : Type) [Fintype X] [DecidableEq X] (w : X → ℝ), (∀ x, 0 < w x) → ∀ x : X,
    ∑ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / ∑ z, w z) = 0
      ∧ ∑ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / ∑ z, w z) ^ 2 = w x * (1 + w x / ∑ z, w z)

-- Exact proof from Main.lean: must FAIL.
theorem frustrationPythagoras_mutant : FrustrationPythagoras_Mutant := by
  intro X _ _ w hw x
  have hW : 0 < ∑ y, w y := Finset.sum_pos (fun y _ => hw y) ⟨x, Finset.mem_univ x⟩
  set W := ∑ z, w z with hWdef
  constructor
  · have : ∀ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / W) = (if y = x then w y else 0) - w y * (w x / W) := by
      intro y; split_ifs <;> ring
    rw [Finset.sum_congr rfl fun y _ => this y, Finset.sum_sub_distrib, ← Finset.sum_mul]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    rw [← hWdef]; field_simp; ring
  · have : ∀ y, w y * ((if y = x then (1 : ℝ) else 0) - w x / W) ^ 2
        = (if y = x then w y * (1 - 2 * (w x / W)) else 0) + w y * (w x / W) ^ 2 := by
      intro y; split_ifs <;> ring
    rw [Finset.sum_congr rfl fun y _ => this y, Finset.sum_add_distrib, ← Finset.sum_mul]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    rw [← hWdef]; field_simp; ring

end Article2Kneser.Mutant2
