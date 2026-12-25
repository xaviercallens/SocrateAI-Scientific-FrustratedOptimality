import Statements

namespace Article2Kneser.Mutant3

-- Mutant 3: Wrong second eigenvalue 1801 instead of 1800 in Rank16.
def Rank16_Mutant : Prop :=
  (286 : ℤ) * 18225 = 405 * 12870
  ∧ (14670 : ℤ) + 18225 = 32895 ∧ (12870 : ℤ) + 20025 = 32895 ∧ (32895 : ℤ) = 2 ^ 15 + 2 ^ 7 - 1
  ∧ (14670 : ℤ) * 405 + 18225 * (-286) = 1801 * 405 ∧ (12870 : ℤ) * 405 + 20025 * (-286) = 1801 * (-286)
  ∧ (286 : ℤ) * 405 + 405 * (-286) = 0
  ∧ (∀ t : ℤ, (14670 - t) * (20025 - t) - 18225 * 12870 = (t - 32895) * (t - 1801))
  ∧ (1800 : ℤ) = (-24) * (1 + 2 + 4 + 8) + 2 ^ 4 + 2 ^ 5 + 2 ^ 6 + 2 * 2 ^ 7 + 2 ^ 8 + 2 ^ 9 + 2 ^ 10
  ∧ (286 : ℚ) / (286 + 405) = 286 / 691 ∧ (405 : ℚ) / (286 + 405) = 405 / 691

-- Exact proof from Main.lean: must FAIL.
theorem rank16_mutant : Rank16_Mutant := by
  refine ⟨by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num, by norm_num,
    fun t => by ring, by norm_num, by norm_num, by norm_num⟩

end Article2Kneser.Mutant3
