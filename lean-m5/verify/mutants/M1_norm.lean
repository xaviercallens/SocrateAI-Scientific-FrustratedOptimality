/-
  LeechM5/Bridge.lean — Leech track, milestone M5 of `lean/ROADMAP_LEECH.md`.

  The coefficients `leechCoeff m` (σ-formula, `LeechCoeff.lean`) are the representation numbers of
  the Leech lattice: the number of lattice vectors of norm 2m.

  The lattice (`TauCeti.leechLattice`, Construction B of the Golay code plus one
  glue vector) and the theorem `representationNumber_leechLattice_two_mul` are from TauCeti
  (https://github.com/TauCetiProject/TauCeti, commit d91980bd, Apache-2.0). This file only joins
  that theorem to `leechCoeff_eq_sigma_sub_tau` (milestone M1b).

  Written by an AI (Claude Code). STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechTau
import TauCeti.NumberTheory.ModularForms.ThetaSeries.Leech

open ArithmeticFunction LSeries TauCeti.IntegralLattice
open scoped ArithmeticFunction.sigma

namespace FrustratedOptimality.Leech

/-- **M5.** For m ≥ 1, the coefficient a(m) is the number of Leech lattice vectors of norm 2m. -/
theorem leechCoeff_eq_representationNumber {m : ℕ} (hm : 1 ≤ m) :
    leechCoeff m = (TauCeti.leechLattice.representationNumber (4 * m) : ℂ) := by
  have h1 := leechCoeff_eq_sigma_sub_tau (n := m) (by omega)
  have h2 := representationNumber_leechLattice_two_mul (m := m) (by omega)
  have ht : tau m = (PowerSeries.coeff m) (UpperHalfPlane.qExpansion 1 ModularForm.discriminant) := by
    rw [tau, CuspForm.coe_discriminant]
  rw [h2, ← ht]
  linear_combination (1 / 691 : ℂ) * h1

end FrustratedOptimality.Leech
