import Main

namespace Article2Kneser.Mutant6
open Finset

-- Mutant 6: Drop the mass-symmetry hypothesis from ComplementStable.
def ComplementStable_Mutant : Prop :=
  ∀ (X : Type) [Fintype X] (w : X → ℝ) (N : X → X → ℝ) (c : ℝ),
    (∀ x, ∑ y, N x y = c) →
    ∀ f : X → ℝ, ∑ x, w x * f x = 0 → ∑ x, w x * (∑ y, N x y * f y) = 0

-- Proof adapted only for arity (no symmetry hypothesis available): must FAIL.
theorem complementStable_mutant : ComplementStable_Mutant := by
  intro X _ w N c hc f hf
  have : ∀ x, w x * f x * ∑ y, N x y = c * (w x * f x) := by
    intro x; rw [hc x]; ring
  rw [Finset.sum_congr rfl fun x _ => this x, ← Finset.mul_sum, hf, mul_zero]

end Article2Kneser.Mutant6
