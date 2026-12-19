/-
Harmonic.CrystalDensity (PROPOSED, no tier; independent verification owed).
Assembly only: combines `Harmonic.R3Summable.r3_LSeriesSummable` (Σ r₃(n) n^(-σ) summable for σ > 3/2)
with `Harmonic.RelativeDensity.zeros_relatively_dense_generic`.
Statement: for any f with ‖f n‖ ≤ r₃(n) (box count of ℤ³), a zero z0 with Re z0 > 3/2 and a point w with
Re w > 3/2 where LSeries f w ≠ 0, the zeros within ε of Re z0 are relatively dense (every window [T, T+L]).
Hypotheses left explicit: the majorant, the certified zero z0, the non-vanishing point w (inputs from Arb
certificates, never combined here). NOT claimed: L explicit, any count or proportion of zeros.
-/
import Mathlib
import Harmonic.R3Summable
import Harmonic.RelativeDensity

open Complex LSeries

namespace Harmonic.CrystalDensity

theorem crystal_zeros_relatively_dense_r3 {f : ℕ → ℂ}
    (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ))
    {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
    ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + L ∧
      LSeries f s = 0 :=
  Harmonic.RelativeDensity.zeros_relatively_dense_generic
    (Harmonic.InfiniteZeros.crystal_summable (g := fun n => (Harmonic.R3Summable.r3 n : ℝ)) hfg
      (fun n => Nat.cast_nonneg _) (fun σ hσ => Harmonic.R3Summable.r3_LSeriesSummable hσ))
    hz0 h0 hw hw0 hε

#print axioms crystal_zeros_relatively_dense_r3

end Harmonic.CrystalDensity
