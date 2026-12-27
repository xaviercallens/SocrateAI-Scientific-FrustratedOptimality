import Statements

namespace Article2Kneser.Mutant4

-- Mutant 4: Wrong inequality minimiser h = 3 (12A2) instead of h = 4 (8A3) in Rank24GenusOne.
def Rank24GenusOne_Mutant : Prop :=
  (∀ h : ℚ, (65520 : ℚ) / 691 * (1 + 2 ^ 11) + (24 * h - 65520 / 691) * (-24) = 196560 - 576 * h)
  ∧ (∀ h : ℤ, (24 * (h : ℚ) - 65520 / 691) ≠ 0)
  ∧ (∀ h ∈ ([46, 30, 25, 22, 18, 16, 14, 13, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0] : List ℚ),
      |24 * (3 : ℚ) - 65520 / 691| ≤ |24 * h - 65520 / 691|)

-- Exact proof from Main.lean: must FAIL (specifically on branch h = 4).
theorem rank24GenusOne_mutant : Rank24GenusOne_Mutant := by
  refine ⟨fun h => by ring, fun h hh => ?_, ?_⟩
  · have h1 : (h : ℚ) * 691 = 2730 := by
      field_simp at hh; linarith
    have h2 : (h * 691 : ℤ) = 2730 := by exact_mod_cast h1
    omega
  · intro h hh
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hh
    rcases hh with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
      norm_num [abs_le, abs_of_nonneg, abs_of_nonpos, le_abs]

end Article2Kneser.Mutant4
