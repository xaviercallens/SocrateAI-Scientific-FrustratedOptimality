import Triangular.Poisson2Coset
import Triangular.PeriodicDeficit

/-!
# A4 Round 3, gap (c) glue: `DeficitIdentity` from a shifted Poisson identity

`deficit_identity_of_poisson`: for a `ℤ`-lattice `L` of covolume `n` with `n` distinct cosets (`hv`), a basis `b` of `L`,
`α > 0`, real functions `f, f̂` satisfying `ShiftedPoisson L b f f̂` (the only analytic hypothesis) and the paper's eq. (10)
`EA α = f̂(0) - f(0)`, the statement of `PeriodicDeficit.DeficitIdentity L v α f T` holds with
`T = Tpaper L v b f̂ = (1/n²) Σ_{p ≠ 0} f̂(ξ_p) |S(ξ_p)|²`, and the deficit terms are summable.
-/

namespace TriangularPeriodic

open Poisson2

theorem deficit_identity_of_poisson {n : ℕ} [NeZero n] (L : Submodule ℤ Plane) [DiscreteTopology L]
    [IsZLattice ℝ L] (v : Fin n → Plane) (hv : ∀ i j, v i - v j ∈ L → i = j)
    (hcov : ZLattice.covolume L = n) (b : Module.Basis (Fin 2) ℤ L) {α : ℝ} (hα : 0 < α)
    (f fh : Plane → ℝ) (hP : ShiftedPoisson L b f fh) (hA : EA α = fh 0 - f 0) :
    DeficitIdentity L v α f (Tpaper L v b fh) ∧
      Summable fun p : PairIdx L v => gaussW α (pairDisp L v p) - f (pairDisp L v p) := by
  have hG : Summable fun p : PairIdx L v => gaussW α ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) :=
    (summable_gauss_pairs_alpha L hα v).subtype _
  obtain ⟨h1, h2⟩ := deficit_core L v b hv hcov f fh (gaussW α) hP hG (EA α) hA
  exact ⟨h1, h2⟩

end TriangularPeriodic

#print axioms TriangularPeriodic.deficit_identity_of_poisson
