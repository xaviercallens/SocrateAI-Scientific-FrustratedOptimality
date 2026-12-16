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
    leechCoeff m = (TauCeti.leechLattice.representationNumber (2 * m) : ℂ) := by
  have h1 := leechCoeff_eq_sigma_sub_tau (n := m) (by omega)
  have h2 := representationNumber_leechLattice_two_mul (m := m) (by omega)
  have ht : tau m = (PowerSeries.coeff m) (UpperHalfPlane.qExpansion 1 ModularForm.discriminant) := by
    rw [tau, CuspForm.coe_discriminant]
  rw [h2, ← ht]
  linear_combination (1 / 691 : ℂ) * h1

/-- The Dirichlet series of the σ-formula coefficients is the Dirichlet series
Σ_{n≥1} r_Λ(2n) n^{-s} of the Leech lattice. It holds for every s, because the two coefficient
sequences agree at every n ≥ 1 (`LSeries` ignores n = 0); for Re s > 12 both sides converge
absolutely (`leechLattice_LSeriesSummable`). -/
theorem LSeries_leechCoeff_eq_representationNumber (s : ℂ) :
    LSeries leechCoeff s =
      LSeries (fun n : ℕ =>
        (TauCeti.leechLattice.representationNumber (2 * n) : ℂ)) s :=
  LSeries_congr (fun {_} hn => leechCoeff_eq_representationNumber (Nat.one_le_iff_ne_zero.mpr hn)) s

/-- Absolute convergence of the lattice series for Re s > 12. -/
theorem leechLattice_LSeriesSummable {s : ℂ} (hs : 12 < s.re) :
    LSeriesSummable (fun n : ℕ =>
      (TauCeti.leechLattice.representationNumber (2 * n) : ℂ)) s :=
  (LSeriesSummable_congr s (fun {_} hn =>
    leechCoeff_eq_representationNumber (Nat.one_le_iff_ne_zero.mpr hn))).mp
    (leechCoeff_LSeriesSummable hs)

/-- M2a restated for the lattice: no zero in Re s ≥ 14. -/
theorem leechLattice_LSeries_ne_zero_of_fourteen_le_re {s : ℂ} (hs : 14 ≤ s.re) :
    LSeries (fun n : ℕ =>
      (TauCeti.leechLattice.representationNumber (2 * n) : ℂ)) s ≠ 0 := by
  rw [← LSeries_leechCoeff_eq_representationNumber]
  exact leech_LSeries_ne_zero_of_fourteen_le_re hs

end FrustratedOptimality.Leech

#print axioms FrustratedOptimality.Leech.leechCoeff_eq_representationNumber
#print axioms FrustratedOptimality.Leech.LSeries_leechCoeff_eq_representationNumber
#print axioms FrustratedOptimality.Leech.leechLattice_LSeriesSummable
#print axioms FrustratedOptimality.Leech.leechLattice_LSeries_ne_zero_of_fourteen_le_re
