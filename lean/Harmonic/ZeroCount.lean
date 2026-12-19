/-
Harmonic.ZeroCount — LINEAR LOWER BOUND on the number of distinct zeros.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  PROPOSED, not independently verified; no tier set.

From `Harmonic.RelativeDensity.zeros_relatively_dense_generic` (every window `[T, T+L]` contains the
height of a zero in the strip `|Re s - Re z0| < ε`): the disjoint windows `[2Lk, 2Lk + L]`, `k < n`,
give `n` zeros with pairwise distinct imaginary parts.  Result: for `T ≥ 4L`, a Finset of distinct
zeros in the strip with `0 ≤ Im s ≤ T` and card `≥ T / (4L)`, i.e. `c = 1/(4L)`, `T0 = 4L`.
Stated with a Finset of distinct zeros (finiteness of the full zero set in the strip is NOT claimed:
for large ε the strip leaves the half-plane of analyticity).
NOT claimed: explicit `L`; an upper bound or an asymptotic.  Nothing assumed beyond the hypotheses.
CAVEAT (verifier note): the conclusion does not require Re s > σ1. If the strip |Re s - Re z0| < ε leaves the summability half-plane, Mathlib's LSeries is 0 there by convention (a junk zero). The zeros are genuine only when the strip lies inside Re s > σ1 (small ε).
-/
import Mathlib
import Harmonic.R3Summable
import Harmonic.RelativeDensity
import Harmonic.CrystalDensity

open Complex

namespace Harmonic.ZeroCount

/-- Abstract counting step: relative density with gap `L` gives `≥ T/(4L)` distinct points
with `0 ≤ Im ≤ T` for `T ≥ 4L`. -/
theorem count_of_dense {Z : ℂ → Prop} {L : ℝ} (hL : 0 < L)
    (h : ∀ T : ℝ, ∃ s : ℂ, Z s ∧ T ≤ s.im ∧ s.im ≤ T + L) :
    ∀ T : ℝ, 4 * L ≤ T → ∃ S : Finset ℂ, (∀ s ∈ S, Z s ∧ 0 ≤ s.im ∧ s.im ≤ T) ∧
      T / (4 * L) ≤ (S.card : ℝ) := by
  intro T hT
  choose g hg using fun k : ℕ => h (2 * L * k)
  have hT0 : 0 ≤ T := by linarith
  set n : ℕ := ⌊T / (2 * L)⌋₊ with hn
  have hnle : (n : ℝ) ≤ T / (2 * L) := Nat.floor_le (by positivity)
  have hnlt : T / (2 * L) < n + 1 := Nat.lt_floor_add_one _
  have hinj : Set.InjOn g (Finset.range n : Set ℕ) := by
    intro a ha b hb hab
    simp only [Finset.coe_range, Set.mem_Iio] at ha hb
    by_contra hne
    rcases lt_or_gt_of_ne hne with hlt | hlt
    · have h1 := (hg a).2.2
      have h2 := (hg b).2.1
      have : (a : ℝ) + 1 ≤ b := by exact_mod_cast hlt
      rw [hab] at h1
      nlinarith
    · have h1 := (hg b).2.2
      have h2 := (hg a).2.1
      have : (b : ℝ) + 1 ≤ a := by exact_mod_cast hlt
      rw [← hab] at h1
      nlinarith
  refine ⟨(Finset.range n).image g, ?_, ?_⟩
  · intro s hs
    obtain ⟨k, hk, rfl⟩ := Finset.mem_image.mp hs
    have hk' : (k : ℝ) + 1 ≤ n := by exact_mod_cast Finset.mem_range.mp hk
    have h3 : 2 * L * ((k : ℝ) + 1) ≤ T := by
      have := hk'.trans hnle
      rwa [le_div_iff₀ (by positivity), mul_comm] at this
    have hk0 : (0 : ℝ) ≤ k := Nat.cast_nonneg k
    refine ⟨(hg k).1, ?_, ?_⟩
    · have := (hg k).2.1
      nlinarith
    · have := (hg k).2.2
      nlinarith
  · rw [Finset.card_image_of_injOn hinj, Finset.card_range]
    have e : T / (2 * L) = 2 * (T / (4 * L)) := by field_simp; ring
    have hu : 1 ≤ T / (4 * L) := by rw [le_div_iff₀ (by positivity)]; linarith
    linarith

/-- **Linear lower bound for the translated zeros.** Same hypotheses as
`RelativeDensity.zeros_relatively_dense_generic`: there are `c > 0`, `T0` such that for every
`T ≥ T0` there is a finite set of distinct zeros of `LSeries f` in the strip
`|Re s - Re z0| < ε`, `0 ≤ Im s ≤ T`, with at least `c * T` elements. -/
theorem zeros_linear_lower_bound {f : ℕ → ℂ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
    ∃ c T0 : ℝ, 0 < c ∧ ∀ T : ℝ, T0 ≤ T → ∃ S : Finset ℂ,
      (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
      c * T ≤ (S.card : ℝ) := by
  obtain ⟨L, hL, hd⟩ := Harmonic.RelativeDensity.zeros_relatively_dense_generic hS hz0 h0 hw hw0 hε
  refine ⟨1 / (4 * L), 4 * L, by positivity, fun T hT => ?_⟩
  obtain ⟨S, hS1, hS2⟩ := count_of_dense (Z := fun s => |s.re - z0.re| < ε ∧ LSeries f s = 0) hL
    (fun T => by
      obtain ⟨s, a, b, c, d⟩ := hd T
      exact ⟨s, ⟨a, d⟩, b, c⟩) T hT
  refine ⟨S, fun s hs => ?_, ?_⟩
  · obtain ⟨⟨a, d⟩, b, c⟩ := hS1 s hs
    exact ⟨a, b, c, d⟩
  · rwa [one_div, inv_mul_eq_div]

/-- Crystal corollary (pattern of `Harmonic.CrystalDensity`): `‖f n‖ ≤ r₃ n`, zero `z0` and
non-vanishing `w` with real parts `> 3/2`. -/
theorem crystal_zeros_linear_lower_bound_r3 {f : ℕ → ℂ}
    (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ))
    {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
    ∃ c T0 : ℝ, 0 < c ∧ ∀ T : ℝ, T0 ≤ T → ∃ S : Finset ℂ,
      (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
      c * T ≤ (S.card : ℝ) :=
  zeros_linear_lower_bound
    (Harmonic.InfiniteZeros.crystal_summable (g := fun n => (Harmonic.R3Summable.r3 n : ℝ)) hfg
      (fun n => Nat.cast_nonneg _) (fun σ hσ => Harmonic.R3Summable.r3_LSeriesSummable hσ))
    hz0 h0 hw hw0 hε

#print axioms count_of_dense
#print axioms zeros_linear_lower_bound
#print axioms crystal_zeros_linear_lower_bound_r3

end Harmonic.ZeroCount
