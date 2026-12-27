/-
Harmonic.Closures — the Lean part of three results of 27 Dec 2026 (experiments L1 addendum 3, L3, and track ZC of the
companion repository).  SocrateAI Lab.  Producer: Claude (written with AI assistance).  PROPOSED, not independently
verified; no tier set.  Nothing here is claimed to be new mathematics.

WHAT IS PROVED HERE
* `balance_le_one_iff`  : the balance height `log (a₂/a₁) / log (n₂/n₁)` of two shells is `≤ 1` iff `a₂ n₁ ≤ a₁ n₂`
                          (real analysis; turns the height test into integer arithmetic).
* `rocksalt_low_pairs`  : for the first six shells of the charged rock-salt series (|coefficients| 6, 12, 8, 6, 24, 24)
                          the eleven pairs other than (3,5), (3,6), (4,5), (4,6) satisfy `a₂ n₁ ≤ a₁ n₂` (kernel `decide`).
* `rocksalt_high_pairs` : those four pairs have balance height `> 3/2`, in the form `a₁² n₂³ < a₂² n₁³`.
* `pairs_nodup`, `pairs_cover` : the two lists are without repetition and contain all 15 pairs with the right
                          coefficients (added after review).
* `mixture_pos`         : if `F > 0` everywhere and `F` is integrable for a non-zero measure `μ`, then `∫ F dμ > 0`
                          (the last step of the "family of potentials" argument).
WHAT IS ONLY LINEAR ARITHMETIC OR LOGIC, WITH THE ANALYSIS AS EXPLICIT HYPOTHESES (say so when quoting)
* `bohr_excludes`       : Bohr's theorem (`σu ≤ θ`) and Bohr's inequality (`σa ≤ σu + 1/2`) are HYPOTHESES.
* `landau_skeleton`     : Landau's theorem is a HYPOTHESIS.
NOT IN LEAN: Bohr's theorem, Landau's theorem, the exchange of sum and integral (Tonelli, Fubini), every numerical
certificate (ball arithmetic, outside Lean).
-/
import Mathlib

open MeasureTheory

namespace Harmonic.Closures

theorem balance_le_one_iff {a1 a2 n1 n2 : ℝ} (ha1 : 0 < a1) (ha2 : 0 < a2) (hn1 : 0 < n1) (hn : n1 < n2) :
    Real.log (a2 / a1) / Real.log (n2 / n1) ≤ 1 ↔ a2 * n1 ≤ a1 * n2 := by
  have hn2 : 0 < n2 := hn1.trans hn
  have hq : 1 < n2 / n1 := by rw [one_lt_div hn1]; exact hn
  have hlog : 0 < Real.log (n2 / n1) := Real.log_pos hq
  rw [div_le_one hlog, Real.log_le_log_iff (div_pos ha2 ha1) (div_pos hn2 hn1), div_le_div_iff₀ ha1 hn1]
  constructor <;> intro h <;> linarith

/-- (n₁, a₁, n₂, a₂) for the eleven pairs with balance height ≤ 1. -/
def lowPairs : List (ℕ × ℕ × ℕ × ℕ) :=
  [(1,6,2,12), (1,6,3,8), (1,6,4,6), (1,6,5,24), (1,6,6,24), (2,12,3,8), (2,12,4,6), (2,12,5,24), (2,12,6,24),
   (3,8,4,6), (5,24,6,24)]

theorem rocksalt_low_pairs : ∀ p ∈ lowPairs, p.2.2.2 * p.1 ≤ p.2.1 * p.2.2.1 := by decide

def highPairs : List (ℕ × ℕ × ℕ × ℕ) := [(3,8,5,24), (3,8,6,24), (4,6,5,24), (4,6,6,24)]

theorem rocksalt_high_pairs : ∀ p ∈ highPairs, p.2.1 ^ 2 * p.2.2.1 ^ 3 < p.2.2.2 ^ 2 * p.1 ^ 3 := by decide

theorem pairs_count : lowPairs.length + highPairs.length = 15 := by decide

/-- |coefficient| of shell `n` of the charged rock-salt series, `n = 1..6` (0 elsewhere). -/
def coef (n : ℕ) : ℕ := [0, 6, 12, 8, 6, 24, 24].getD n 0

/-- Added after the cross-family review (a duplicated pair passed `pairs_count`): the two lists have no repetition and
contain every pair `1 ≤ n₁ < n₂ ≤ 6`, each with the right coefficients. -/
theorem pairs_nodup : (lowPairs ++ highPairs).Nodup := by decide

theorem pairs_cover : ∀ n1 ∈ List.range 7, ∀ n2 ∈ List.range 7, 1 ≤ n1 → n1 < n2 →
    (n1, coef n1, n2, coef n2) ∈ lowPairs ++ highPairs := by decide

/-- Linear arithmetic only: `hU` is Bohr's theorem (1913), `hB` is Bohr's inequality; both are hypotheses. -/
theorem bohr_excludes {σa σu θ σ0 r : ℝ} (hB : σa ≤ σu + 1 / 2) (hU : σu ≤ θ) (ha : σa = 3 / 2)
    (hθ : θ = σ0 - r) (hr : 0 < r) (h0 : σ0 ≤ 1) : False := by linarith

theorem mixture_pos {α : Type*} [MeasurableSpace α] {μ : Measure α} {F : α → ℝ} (hμ : μ ≠ 0)
    (hF : ∀ x, 0 < F x) (hi : Integrable F μ) : 0 < ∫ x, F x ∂μ := by
  rw [integral_pos_iff_support_of_nonneg (fun x => (hF x).le) hi]
  have hs : Function.support F = Set.univ := by
    ext x; simp [Function.mem_support, (hF x).ne']
  rw [hs]; exact Measure.measure_univ_pos.mpr hμ

/-- Logic only: `hL` is Landau's theorem applied to the series (a hypothesis); `hNo` is what the ball-arithmetic
certificate provides. -/
theorem landau_skeleton {EventuallyOneSigned : Prop} {realZero : ℝ → Prop} {reρ : ℝ}
    (hL : EventuallyOneSigned → ∃ σc, realZero σc ∧ reρ ≤ σc)
    (hNo : ∀ σ, reρ ≤ σ → ¬ realZero σ) : ¬ EventuallyOneSigned := by
  intro h; obtain ⟨σc, hz, hle⟩ := hL h; exact hNo σc hle hz

end Harmonic.Closures

#print axioms Harmonic.Closures.balance_le_one_iff
#print axioms Harmonic.Closures.rocksalt_low_pairs
#print axioms Harmonic.Closures.rocksalt_high_pairs
#print axioms Harmonic.Closures.pairs_count
#print axioms Harmonic.Closures.pairs_nodup
#print axioms Harmonic.Closures.pairs_cover
#print axioms Harmonic.Closures.bohr_excludes
#print axioms Harmonic.Closures.mixture_pos
#print axioms Harmonic.Closures.landau_skeleton
