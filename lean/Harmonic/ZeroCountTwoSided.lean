/-
Harmonic.ZeroCountTwoSided — UNIFORM-IN-HEIGHT upper bound on zeros of an L-series, hence N(T) ≤ C·T.
SocrateAI Lab, 19 Dec 2026.  Producer: Claude.  PROPOSED, not independently verified; no tier set.

Proved (see the statements at the end of the file):
* `dominance` : `‖f n‖ ≤ g n`, `g n n^(-σ0)` summable, `f 1 ≠ 0` ⇒ ∃ d : ℕ, `‖F s‖ ≥ ‖f 1‖/2` for `Re s ≥ σ0 + d`.
* `zeros_in_unit_rectangle_le` : for `σ1 < z0.re - ε`, `g` summable at every σ > σ1, `f 1 ≠ 0`,
  there is `C` such that for EVERY `T` every Finset of distinct zeros of `LSeries f` in
  `{|Re s - Re z0| < ε, T ≤ Im s ≤ T+1}` has card `≤ C`  (C independent of T; zeros are counted
  via Jensen with multiplicity ≥ 1 using the identity principle on `{Re > σ1}`).
* `zeros_card_le_linear` : every such Finset in `0 ≤ Im ≤ T` has card `≤ C (T+1)`.
* `zeros_two_sided` : combined with `ZeroCount.zeros_linear_lower_bound`: `c1 T ≤ #(lower Finset)` and
  every Finset of zeros in the strip with `0 ≤ Im ≤ T` has card `≤ c2 T`, for `T ≥ T0`.
* `crystal_zeros_two_sided_r3` : the case `g = r3`, `σ1 = 3/2`.
Geometry fixed explicitly: ε must satisfy `σ1 < z0.re - ε` (the whole strip inside the analyticity
half-plane); then σ0 = (σ1 + z0.re - ε)/2, one disc of radius `r = m + δ/2` about
`σc + i(T+1/2)` with `δ = z0.re - ε - σ0`, `m = σc - (z0.re - ε) ≥ 1/(4δ)` covers the rectangle.
Assumed: only the stated hypotheses (g summable at every σ > σ1 in the `n^(-σ)` form).  `C` not explicit
in closed form (it is `log(max 1 B/(‖f 1‖/2))/log(R/r)`, B majorant sum at σ0 — it is explicit in B).
Gap: none known for the stated claims.
-/
import Mathlib
import Harmonic.ZeroUpperBound
import Harmonic.ZeroCount
import Harmonic.R3Summable

open Complex Metric Set

namespace Harmonic.ZeroCountTwoSided

open Harmonic.ZeroUpperBound

/-- Dominance of the first term. -/
theorem dominance {f : ℕ → ℂ} {g : ℕ → ℝ} (hg : ∀ n, ‖f n‖ ≤ g n) {σ0 : ℝ}
    (hsum : Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ0))
    (hf1 : f 1 ≠ 0) :
    ∃ d : ℕ, ∀ s : ℂ, σ0 + d ≤ s.re → ‖f 1‖ / 2 ≤ ‖LSeries f s‖ := by
  set a : ℕ → ℝ := fun n => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ0 with ha
  have ha0 : ∀ n, 0 ≤ a n := by
    intro n
    by_cases hn : n = 0
    · simp [ha, hn]
    · have : (0:ℝ) < n := by exact_mod_cast Nat.pos_of_ne_zero hn
      simp only [ha, hn, if_false]
      exact div_nonneg ((norm_nonneg _).trans (hg n)) (Real.rpow_pos_of_pos this _).le
  set B := ∑' n, a n with hB
  have hB0 : 0 ≤ B := tsum_nonneg ha0
  have hf1p : 0 < ‖f 1‖ := norm_pos_iff.mpr hf1
  obtain ⟨d, hd⟩ := exists_pow_lt_of_lt_one (x := ‖f 1‖ / (2 * (B + 1))) (y := (1/2 : ℝ))
    (by positivity) (by norm_num)
  refine ⟨d, fun s hs => ?_⟩
  have hs0 : σ0 ≤ s.re := by
    have : (0:ℝ) ≤ d := Nat.cast_nonneg d
    linarith
  have hb : Summable (fun n => ‖LSeries.term f s n‖) :=
    Summable.of_nonneg_of_le (fun n => norm_nonneg _) (norm_term_le hg hs0) hsum
  have hts : Summable (fun n => LSeries.term f s n) := hb.of_norm
  -- termwise bound for n ≠ 1
  have hterm : ∀ n, ‖(if n = 1 then 0 else LSeries.term f s n)‖ ≤ a n * (1/2 : ℝ) ^ d := by
    intro n
    by_cases h1 : n = 1
    · simp only [h1, if_true, norm_zero]; exact mul_nonneg (ha0 _) (by positivity)
    · simp only [h1, if_false]
      by_cases h0 : n = 0
      · simp [h0, ha]
      · have hn2 : (2:ℝ) ≤ n := by
          have : 2 ≤ n := by omega
          exact_mod_cast this
        have hnp : (0:ℝ) < n := by linarith
        have hle := norm_term_le hg hs (n := n)
        have hle2 : ‖LSeries.term f s n‖ ≤ g n / (n : ℝ) ^ (σ0 + d) := by
          have := norm_term_le hg (σ0 := σ0 + d) (s := s) hs n
          simpa [h0] using this
        refine hle2.trans ?_
        have e : (n : ℝ) ^ (σ0 + (d:ℝ)) = (n : ℝ) ^ σ0 * (n : ℝ) ^ d := by
          rw [Real.rpow_add hnp, Real.rpow_natCast]
        have h2d : (2:ℝ) ^ d ≤ (n : ℝ) ^ d := pow_le_pow_left₀ (by norm_num) hn2 d
        have hp : 0 < (n : ℝ) ^ σ0 := Real.rpow_pos_of_pos hnp _
        have hg0 : 0 ≤ g n := (norm_nonneg _).trans (hg n)
        have hrhs : a n * (1/2:ℝ)^d = g n / ((n:ℝ)^σ0 * 2^d) := by
          simp only [ha, h0, ite_false]; rw [one_div, inv_pow]; field_simp
        rw [e, hrhs]
        exact div_le_div_of_nonneg_left hg0 (by positivity) (mul_le_mul_of_nonneg_left h2d hp.le)
  have hsb : Summable (fun n => ‖(if n = 1 then 0 else LSeries.term f s n)‖) :=
    Summable.of_nonneg_of_le (fun n => norm_nonneg _) hterm (hsum.mul_right _)
  have hmain : LSeries f s = f 1 + ∑' n, (if n = 1 then 0 else LSeries.term f s n) := by
    unfold LSeries
    rw [hts.tsum_eq_add_tsum_ite 1]
    congr 1
    simp [LSeries.term_def]
  have hrest : ‖∑' n, (if n = 1 then 0 else LSeries.term f s n)‖ ≤ B * (1/2 : ℝ) ^ d :=
    ((norm_tsum_le_tsum_norm hsb).trans (hsb.tsum_le_tsum hterm (hsum.mul_right _))).trans
      (by rw [tsum_mul_right])
  have hB1 : B * (1/2 : ℝ) ^ d ≤ ‖f 1‖ / 2 := by
    have h1 : (1/2 : ℝ) ^ d < ‖f 1‖ / (2 * (B + 1)) := hd
    rw [lt_div_iff₀ (by positivity)] at h1
    nlinarith
  rw [hmain]
  have := norm_sub_norm_le (f 1) (-(∑' n, (if n = 1 then 0 else LSeries.term f s n)))
  have h3 : ‖f 1 - -(∑' n, (if n = 1 then 0 else LSeries.term f s n))‖ ≤
      ‖f 1 + ∑' n, (if n = 1 then 0 else LSeries.term f s n)‖ := by simp [sub_neg_eq_add]
  rw [norm_neg] at this
  linarith

/-- zeros of an analytic function (not zero at `c`) have divisor `≥ 1`, and divisor `≥ 0` everywhere. -/
theorem divisor_facts {F : ℂ → ℂ} {σ1 : ℝ} (hA : AnalyticOnNhd ℂ F {z : ℂ | σ1 < z.re})
    {c : ℂ} (hc : σ1 < c.re) (hFc : F c ≠ 0) {U : Set ℂ} (hU : U ⊆ {z : ℂ | σ1 < z.re}) (u : ℂ) :
    0 ≤ MeromorphicOn.divisor F U u ∧ (u ∈ U → F u = 0 → 1 ≤ MeromorphicOn.divisor F U u) := by
  have hAU : AnalyticOnNhd ℂ F U := hA.mono hU
  by_cases hu : u ∈ U
  · rw [MeromorphicOn.AnalyticOnNhd.divisor_apply hAU hu]
    have hne : analyticOrderAt F u ≠ ⊤ → F u = 0 → (1:ℤ) ≤ ((analyticOrderAt F u).map (Nat.cast : ℕ → ℤ)).untop₀ := by
      intro htop h0
      obtain ⟨k, hk⟩ := ENat.ne_top_iff_exists.mp htop
      have hk0 : k ≠ 0 := by
        rintro rfl
        have : analyticOrderAt F u = 0 := by rw [← hk]; rfl
        exact ((hAU u hu).analyticOrderAt_eq_zero.mp this) h0
      rw [← hk]
      simp only [ENat.some_eq_coe, ENat.map_coe, WithTop.untop₀_coe]
      exact_mod_cast Nat.one_le_iff_ne_zero.mpr hk0
    refine ⟨?_, fun _ h0 => ?_⟩
    · by_cases htop : analyticOrderAt F u = ⊤
      · rw [htop]; simp
      · obtain ⟨k, hk⟩ := ENat.ne_top_iff_exists.mp htop
        rw [← hk]; simp
    · refine hne ?_ h0
      intro htop
      rw [analyticOrderAt_eq_top] at htop
      have hpre : IsPreconnected {z : ℂ | σ1 < z.re} := (convex_halfSpace_re_gt σ1).isPreconnected
      have := hA.eqOn_zero_of_preconnected_of_eventuallyEq_zero hpre (hU hu) htop hc
      exact hFc this
  · simp [MeromorphicOn.divisor_def, hu]

/-- **Uniform bound in a unit-height rectangle.** -/
theorem zeros_in_unit_rectangle_le {f : ℕ → ℂ} {g : ℕ → ℝ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) (hg : ∀ n, ‖f n‖ ≤ g n)
    (hgs : ∀ σ : ℝ, σ1 < σ → Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ))
    (hf1 : f 1 ≠ 0) {z0 : ℂ} {ε : ℝ} (hε : 0 < ε) (hσ : σ1 < z0.re - ε) :
    ∃ C : ℝ, ∀ (T : ℝ) (S : Finset ℂ),
      (∀ s ∈ S, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + 1 ∧ LSeries f s = 0) →
      (S.card : ℝ) ≤ C := by
  set a : ℝ := z0.re - ε with ha
  set σ0 : ℝ := (σ1 + a) / 2 with hσ0
  have hσ01 : σ1 < σ0 := by rw [hσ0]; linarith
  set δ : ℝ := a - σ0 with hδ
  have hδp : 0 < δ := by rw [hδ, hσ0]; linarith
  obtain ⟨d, hd⟩ := dominance hg (hgs σ0 hσ01) hf1
  set σc : ℝ := max (max (σ0 + d) (a + 1 / (4 * δ))) (a + 2 * ε) with hσc
  set m : ℝ := σc - a with hm
  have hm1 : 1 / (4 * δ) ≤ m := by rw [hm, hσc]; linarith [le_max_right (σ0 + d) (a + 1 / (4 * δ)), le_max_left (max (σ0 + d) (a + 1 / (4 * δ))) (a + 2 * ε)]
  have hmp : 0 < m := lt_of_lt_of_le (by positivity) hm1
  set r : ℝ := m + δ / 2 with hr
  set R : ℝ := m + δ with hR
  have hrp : 0 < r := by rw [hr]; positivity
  have hrR : r < R := by rw [hr, hR]; linarith
  have hRσ : σc - R = σ0 := by rw [hR, hm, hδ]; ring
  have hmδ : 1 / 4 ≤ m * δ := by
    have := mul_le_mul_of_nonneg_right hm1 hδp.le
    have e : 1 / (4 * δ) * δ = 1 / 4 := by field_simp
    linarith
  set Bv : ℝ := ∑' n : ℕ, (if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ0) with hBv
  refine ⟨Real.log (max 1 Bv / (‖f 1‖ / 2)) / Real.log (R / r), fun T S hS' => ?_⟩
  set c : ℂ := ⟨σc, T + 1 / 2⟩ with hc
  have hcre : c.re = σc := rfl
  have hf1p : 0 < ‖f 1‖ := norm_pos_iff.mpr hf1
  have hdom : ‖f 1‖ / 2 ≤ ‖LSeries f c‖ := hd c (by rw [hcre, hσc]; exact (le_max_left _ _).trans (le_max_left _ _))
  have hFc : LSeries f c ≠ 0 := by
    intro h; rw [h, norm_zero] at hdom; linarith
  have hcσ : σ1 < c.re := by rw [hcre]; linarith [le_max_right (σ0 + d) (a + 1 / (4 * δ)), le_max_left (max (σ0 + d) (a + 1 / (4 * δ))) (a + 2 * ε)]
  have hAn := analytic_of_summable hS
  have hjen := LSeries_zero_count_le (f := f) (g := g) (σ1 := σ1) (c := c) (r := r) (R := R) hS hg
    hrp hrR (by rw [hcre, hRσ]; exact hσ01) (by rw [hcre, hRσ]; exact hgs σ0 hσ01) hFc
  rw [hcre, hRσ] at hjen
  have hball : closedBall c |r| ⊆ {z : ℂ | σ1 < z.re} := by
    intro z hz
    have hz' : ‖z - c‖ ≤ r := by
      have := mem_closedBall_iff_norm.mp hz
      rwa [abs_of_pos hrp] at this
    have h1 : |z.re - c.re| ≤ ‖z - c‖ := by simpa using Complex.abs_re_le_norm (z - c)
    have := (abs_le.mp (h1.trans hz')).1
    show σ1 < z.re
    rw [hcre] at this
    have : σc - r ≤ z.re := by linarith
    have : σc - r = σ0 + δ / 2 := by rw [hr, hm, hδ]; ring
    linarith
  -- S inside the ball
  have hSin : ∀ s ∈ S, s ∈ closedBall c |r| := by
    intro s hs
    obtain ⟨h1, h2, h3, _⟩ := hS' s hs
    rw [mem_closedBall_iff_norm, abs_of_pos hrp]
    have hre1 : |s.re - σc| ≤ m := by
      rw [abs_le]
      have := abs_lt.mp h1
      constructor <;> linarith [hm, ha, le_max_right (max (σ0 + d) (a + 1 / (4 * δ))) (a + 2 * ε)]
    have him : |s.im - (T + 1/2)| ≤ 1/2 := by rw [abs_le]; constructor <;> linarith
    have hnorm : ‖s - c‖ ^ 2 = (s.re - σc) ^ 2 + (s.im - (T + 1/2)) ^ 2 := by
      rw [Complex.sq_norm, Complex.normSq_apply]
      simp [hc]; ring
    have hsq1 : (s.re - σc) ^ 2 ≤ m ^ 2 := by
      rw [← sq_abs]; exact pow_le_pow_left₀ (abs_nonneg _) hre1 2
    have hsq2 : (s.im - (T + 1/2)) ^ 2 ≤ 1 / 4 := by
      rw [← sq_abs]; nlinarith [abs_nonneg (s.im - (T + 1/2))]
    have : ‖s - c‖ ^ 2 ≤ r ^ 2 := by
      rw [hnorm, hr]; nlinarith
    exact abs_le_of_sq_le_sq' this hrp.le |>.2
  -- finsum ≥ card
  have hfin : (MeromorphicOn.divisor (LSeries f) (closedBall c |r|)).support.Finite :=
    (MeromorphicOn.divisor (LSeries f) (closedBall c |r|)).finiteSupport (isCompact_closedBall _ _)
  set D := fun u => MeromorphicOn.divisor (LSeries f) (closedBall c |r|) u with hD
  have hDfac := divisor_facts hAn hcσ hFc hball
  have hsupp : (Function.support D) ⊆ ↑(hfin.toFinset ∪ S) := by
    intro u hu
    exact Finset.mem_coe.mpr (Finset.mem_union_left _ (hfin.mem_toFinset.mpr hu))
  have hfs : ∑ᶠ u, D u = ∑ u ∈ hfin.toFinset ∪ S, D u := finsum_eq_sum_of_support_subset _ hsupp
  have h1 : ∑ u ∈ S, D u ≤ ∑ u ∈ hfin.toFinset ∪ S, D u :=
    Finset.sum_le_sum_of_subset_of_nonneg Finset.subset_union_right
      (fun u _ _ => (hDfac u).1)
  have h2 : (S.card : ℤ) ≤ ∑ u ∈ S, D u := by
    have : ∑ u ∈ S, (1:ℤ) ≤ ∑ u ∈ S, D u :=
      Finset.sum_le_sum (fun u hu => (hDfac u).2 (hSin u hu) (hS' u hu).2.2.2)
    simpa using this
  have hcardle : (S.card : ℝ) ≤ Real.log (max 1 Bv / ‖LSeries f c‖) / Real.log (R / r) := by
    have : ((S.card : ℤ) : ℝ) ≤ ((∑ᶠ u, D u : ℤ) : ℝ) := by
      exact_mod_cast h2.trans (hfs ▸ h1)
    simpa using this.trans hjen
  refine hcardle.trans ?_
  have hlogpos : 0 < Real.log (R / r) := Real.log_pos (by rw [lt_div_iff₀ hrp]; linarith)
  refine div_le_div_of_nonneg_right (Real.log_le_log ?_ ?_) hlogpos.le
  · have : 0 < ‖LSeries f c‖ := lt_of_lt_of_le (by positivity) hdom
    positivity
  · exact div_le_div_of_nonneg_left (le_trans zero_le_one (le_max_left _ _)) (by positivity) hdom

/-- Linear upper bound: every Finset of zeros in `{|Re s - Re z0| < ε, 0 ≤ Im ≤ T}` has card `≤ C (T+1)`. -/
theorem zeros_card_le_linear {f : ℕ → ℂ} {g : ℕ → ℝ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) (hg : ∀ n, ‖f n‖ ≤ g n)
    (hgs : ∀ σ : ℝ, σ1 < σ → Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ))
    (hf1 : f 1 ≠ 0) {z0 : ℂ} {ε : ℝ} (hε : 0 < ε) (hσ : σ1 < z0.re - ε) :
    ∃ C : ℝ, 0 ≤ C ∧ ∀ (T : ℝ) (S : Finset ℂ), 0 ≤ T →
      (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) →
      (S.card : ℝ) ≤ C * (T + 1) := by
  obtain ⟨C, hC⟩ := zeros_in_unit_rectangle_le hS hg hgs hf1 hε hσ
  have hC0 : 0 ≤ C := by simpa using hC 0 ∅ (by simp)
  refine ⟨C, hC0, fun T S hT hS' => ?_⟩
  have hmaps : ∀ s ∈ S, (fun s : ℂ => ⌊s.im⌋₊) s ∈ Finset.range (⌊T⌋₊ + 1) := by
    intro s hs
    obtain ⟨_, h0, hT', _⟩ := hS' s hs
    simp only [Finset.mem_range]
    have := Nat.floor_le_floor hT'
    omega
  have hcard := Finset.card_eq_sum_card_fiberwise hmaps
  have hfib : ∀ k ∈ Finset.range (⌊T⌋₊ + 1), ((S.filter (fun s => ⌊s.im⌋₊ = k)).card : ℝ) ≤ C := by
    intro k _
    refine hC k _ (fun s hs => ?_)
    obtain ⟨hs1, hs2⟩ := Finset.mem_filter.mp hs
    obtain ⟨h1, h0, _, h3⟩ := hS' s hs1
    have hk1 : (k : ℝ) ≤ s.im := by rw [← hs2]; exact Nat.floor_le h0
    have hk2 : s.im < k + 1 := by rw [← hs2]; exact Nat.lt_floor_add_one _
    exact ⟨h1, hk1, hk2.le, h3⟩
  have hsum : (S.card : ℝ) ≤ ∑ k ∈ Finset.range (⌊T⌋₊ + 1), C := by
    rw [hcard]; push_cast
    exact Finset.sum_le_sum hfib
  have hN : ((⌊T⌋₊ + 1 : ℕ) : ℝ) ≤ T + 1 := by
    push_cast; linarith [Nat.floor_le hT]
  calc (S.card : ℝ) ≤ ∑ k ∈ Finset.range (⌊T⌋₊ + 1), C := hsum
    _ = ((⌊T⌋₊ + 1 : ℕ) : ℝ) * C := by simp
    _ ≤ (T + 1) * C := mul_le_mul_of_nonneg_right hN hC0
    _ = C * (T + 1) := by ring

/-- **Two-sided bound** (`ε` with `σ1 < z0.re - ε`, `LSeries f z0 = 0`, `f 1 ≠ 0`). -/
theorem zeros_two_sided {f : ℕ → ℂ} {g : ℕ → ℝ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) (hg : ∀ n, ‖f n‖ ≤ g n)
    (hgs : ∀ σ : ℝ, σ1 < σ → Summable (fun n : ℕ => if n = 0 then (0 : ℝ) else g n / (n : ℝ) ^ σ))
    (hf1 : f 1 ≠ 0) {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (hσ : σ1 < z0.re - ε) :
    ∃ c1 c2 T0 : ℝ, 0 < c1 ∧ 0 ≤ c2 ∧ 1 ≤ T0 ∧ ∀ T : ℝ, T0 ≤ T →
      (∃ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
        c1 * T ≤ (S.card : ℝ)) ∧
      (∀ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) →
        (S.card : ℝ) ≤ c2 * T) := by
  obtain ⟨c1, T1, hc1, hlow⟩ := Harmonic.ZeroCount.zeros_linear_lower_bound hS hz0 h0 hw hw0 hε
  obtain ⟨C, hC0, hup⟩ := zeros_card_le_linear hS hg hgs hf1 hε hσ
  refine ⟨c1, 2 * C, max T1 1, hc1, by positivity, le_max_right _ _, fun T hT => ⟨hlow T ((le_max_left _ _).trans hT), fun S hS' => ?_⟩⟩
  have hT1 : 1 ≤ T := (le_max_right _ _).trans hT
  have := hup T S (by linarith) hS'
  nlinarith

/-- Crystal case `g = r3`, `σ1 = 3/2`. -/
theorem crystal_zeros_two_sided_r3 {f : ℕ → ℂ}
    (hfg : ∀ n, ‖f n‖ ≤ (Harmonic.R3Summable.r3 n : ℝ)) (hf1 : f 1 ≠ 0)
    {z0 w : ℂ} (hz0 : 3 / 2 < z0.re) (h0 : LSeries f z0 = 0) (hw : 3 / 2 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (hσ : 3 / 2 < z0.re - ε) :
    ∃ c1 c2 T0 : ℝ, 0 < c1 ∧ 0 ≤ c2 ∧ 1 ≤ T0 ∧ ∀ T : ℝ, T0 ≤ T →
      (∃ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) ∧
        c1 * T ≤ (S.card : ℝ)) ∧
      (∀ S : Finset ℂ, (∀ s ∈ S, |s.re - z0.re| < ε ∧ 0 ≤ s.im ∧ s.im ≤ T ∧ LSeries f s = 0) →
        (S.card : ℝ) ≤ c2 * T) := by
  refine zeros_two_sided
    (Harmonic.InfiniteZeros.crystal_summable (g := fun n => (Harmonic.R3Summable.r3 n : ℝ)) hfg
      (fun n => Nat.cast_nonneg _) (fun σ hσ => Harmonic.R3Summable.r3_LSeriesSummable hσ))
    hfg (fun σ hσ => ?_) hf1 hz0 h0 hw hw0 hε hσ
  have h := Harmonic.R3Summable.r3_lseries_summable_real hσ
  refine h.congr fun n => ?_
  by_cases hn : n = 0
  · subst hn
    simp [Real.zero_rpow (show -σ ≠ 0 by intro h; linarith)]
  · simp [hn, Real.rpow_neg (Nat.cast_nonneg n), div_eq_mul_inv]

#print axioms dominance
#print axioms zeros_in_unit_rectangle_le
#print axioms zeros_card_le_linear
#print axioms zeros_two_sided
#print axioms crystal_zeros_two_sided_r3

end Harmonic.ZeroCountTwoSided
