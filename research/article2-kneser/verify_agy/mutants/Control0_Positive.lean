import Main

namespace Article2Kneser.Control0
-- Positive control in mutants/ folder: must compile cleanly (exit 0), proving the mutant harness works.
theorem control_valid : Statements.SelfAdjoint ∧ Statements.Rank24Masses :=
  ⟨Article2Kneser.selfAdjoint, Article2Kneser.rank24Masses⟩
end Article2Kneser.Control0
