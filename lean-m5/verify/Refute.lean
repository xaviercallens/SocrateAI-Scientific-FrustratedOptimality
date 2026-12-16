import LeechM5.Bridge
open FrustratedOptimality.Leech TauCeti.IntegralLattice

/-- M2 is false: at m = 0 the coefficient is 0 but the lattice has one vector of norm 0. -/
theorem refute_M2 : leechCoeff 0 ≠ (TauCeti.leechLattice.representationNumber (2 * 0) : ℂ) := by
  have h0 : TauCeti.leechLattice.representationNumber 0 = 1 :=
    representationNumber_zero_of_anisotropic TauCeti.isPosDef_leechLattice.anisotropic
  have ha : leechCoeff 0 = 0 := by
    have : a3 0 = 0 := by decide
    simp [leechCoeff, this]
  norm_num [h0, ha]

/-- M1 is false at m = 1: a(1) = 0 but there are 196560 vectors of norm 4 * 1. -/
theorem refute_M1 : leechCoeff 1 ≠ (TauCeti.leechLattice.representationNumber (4 * 1) : ℂ) := by
  have h4 := leechCoeff_eq_representationNumber (m := 2) (by norm_num)
  have h2 : leechCoeff 2 = 196560 := leechCoeff_small.2.1
  have h1 : leechCoeff 1 = 0 := leechCoeff_small.1
  norm_num at h4 ⊢
  rw [h1, ← h4, h2]; norm_num

#print axioms refute_M1
#print axioms refute_M2
