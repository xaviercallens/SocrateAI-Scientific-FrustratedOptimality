-- Adversarial mutant M4 (VR-21 / agy): drop uniqueness hypothesis `huniq` in `not_attained`.
-- Expected outcome: Lean kernel MUST reject with type mismatch.
import Harmonic.BohrPoint
open Complex Harmonic.BohrPoint

theorem mutant_drop_huniq (σ : ℝ) (Z : ℂ → ℂ) (F : (Nat.Primes → ℂ) → ℂ)
    (hlift : ∀ t : ℝ, Z (σ + t * I) = 0 → F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0) :
    ∀ ρ : ℂ, ρ.re = σ → Z ρ ≠ 0 :=
  not_attained σ Z F hlift (fun _ _ _ => rfl)
