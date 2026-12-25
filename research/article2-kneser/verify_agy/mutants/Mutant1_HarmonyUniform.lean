import Statements

namespace Article2Kneser.Mutant1
open Finset

-- Mutant 1: Replace mass-weighted share (w x / ∑ y, w y) by uniform share (1 / card X) in HarmonyEqMassShare.
def HarmonyEqMassShare_Mutant : Prop :=
  ∀ (X : Type) [Fintype X] [DecidableEq X] (w : X → ℝ), (∀ x, 0 < w x) → ∀ x : X,
    (∑ y, w y * (if y = x then (1 : ℝ) else 0) * 1) ^ 2
        = ((1 : ℝ) / (Fintype.card X : ℝ)) * ((∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2) * (∑ y, w y * (1 : ℝ) ^ 2))
      ∧ 0 < ∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2
      ∧ 0 < ∑ y, w y * (1 : ℝ) ^ 2

-- Exact proof from Main.lean: must FAIL.
theorem harmonyEqMassShare_mutant : HarmonyEqMassShare_Mutant := by
  intro X _ _ w hw x
  have hW : 0 < ∑ y, w y := Finset.sum_pos (fun y _ => hw y) ⟨x, Finset.mem_univ x⟩
  have h1 : ∑ y, w y * (if y = x then (1 : ℝ) else 0) * 1 = w x := by simp
  have h2 : ∑ y, w y * (if y = x then (1 : ℝ) else 0) ^ 2 = w x := by simp
  have h3 : ∑ y, w y * (1 : ℝ) ^ 2 = ∑ y, w y := by simp
  rw [h1, h2, h3]
  refine ⟨?_, hw x, hW⟩
  field_simp

end Article2Kneser.Mutant1
