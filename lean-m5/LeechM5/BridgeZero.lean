/-
  LeechM5/BridgeZero.lean — the M3 zero (`LeechZero1.lean`) restated for the Leech lattice.

  Separate file: `LeechM5/Bridge.lean` does not depend on the M3 certificate.
  Lattice and representation numbers: TauCeti (Apache-2.0, commit d91980bd). Written by an AI
  (Claude Code). STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import LeechM5.Bridge
import FrustratedOptimality.LeechZero1

open LSeries

namespace FrustratedOptimality.Leech

/-- **M3 for the lattice counts.** The series Σ r_Λ(2n) n^{-s} of the Leech lattice has a zero
with 12.384 < Re s < 12.385 and 23.3299 < Im s < 23.3300, and it converges there. -/
theorem leechLattice_LSeries_has_zero_beyond_abscissa :
    ∃ s : ℂ, 12.384 < s.re ∧ s.re < 12.385 ∧ 23.3299 < s.im ∧ s.im < 23.3300 ∧
      LSeries (fun n : ℕ =>
        (TauCeti.leechLattice.representationNumber (2 * n) : ℂ)) s = 0 ∧
      LSeriesSummable (fun n : ℕ =>
        (TauCeti.leechLattice.representationNumber (2 * n) : ℂ)) s := by
  obtain ⟨s, h1, h2, h3, h4, h0, -⟩ :=
    FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  refine ⟨s, h1, h2, h3, h4, ?_, leechLattice_LSeriesSummable ?_⟩
  · rw [← LSeries_leechCoeff_eq_representationNumber]
    exact h0
  · exact lt_trans (by norm_num) h1

end FrustratedOptimality.Leech

#print axioms FrustratedOptimality.Leech.leechLattice_LSeries_has_zero_beyond_abscissa
