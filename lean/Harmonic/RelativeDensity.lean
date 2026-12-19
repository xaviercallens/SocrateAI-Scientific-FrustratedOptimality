/-
Harmonic.RelativeDensity — RELATIVE DENSITY of the translated zeros.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  PROPOSED, not independently verified; no tier set.

`FrustratedOptimality.M4.LSeries_zeros_unbounded` only gives zeros of arbitrarily large height.
Here: for `f : ℕ → ℂ` summable at every real `σ > σ1`, one zero `z0` (`σ1 < Re z0`) and one
non-vanishing point `w` (`σ1 < Re w`), for every `ε > 0` there is `L > 0` such that EVERY window
`[T, T + L]` contains the imaginary part of a zero `s` with `|Re s - Re z0| < ε`.

Route (no Kronecker, no Dirichlet): the map `x(t) = (n^(-i t))_{n ≤ N}` lands in the compact unit
polydisc, which is covered by finitely many `η/2`-balls.  For every ball containing a point of the
orbit fix one orbit time `τ_c`; let `M = Σ |τ_c|`.  For any window start `A`, `x(A + M)` lies in some
ball `c`; then `τ = A + M - τ_c ∈ [A, A + 2M]` and, since the `x(t)` are unimodular and
`x(τ) · x(τ_c) = x(A + M)`, `‖n^(-iτ) - 1‖ = ‖x(A+M) - x(τ_c)‖ < η`.  The rest is the Bohr
almost-periodicity estimate and the minimum-modulus step of M4, with the height supplied by the
window lemma instead of by `exists_height_near_one`.

Theorems: `exists_height_near_one_window`, `exists_near_one_radius`, `LSeries_almost_period_window`,
`LSeries_zeros_relatively_dense`, `zeros_relatively_dense_generic` (analyticity discharged from the
summability hypothesis).  Nothing is assumed beyond the stated hypotheses.
NOT claimed: a count (≫ T zeros up to T); only that the gaps between heights of zeros in the
strip are bounded by `L`, with `L` non-explicit (depends on the zero via ε, f).
-/
import Mathlib
import FrustratedOptimality.LeechM4

open Complex Metric

namespace Harmonic.RelativeDensity

open FrustratedOptimality.M4

/-- **Window version of the simultaneous recurrence.** There is `M ≥ 0` such that every window
`[A, A + 2M]` contains a `τ` with `‖n^(-iτ) - 1‖ < η` for all `1 ≤ n ≤ N`. -/
theorem exists_height_near_one_window (N : ℕ) {η : ℝ} (hη : 0 < η) :
    ∃ M : ℝ, 0 ≤ M ∧ ∀ A : ℝ, ∃ τ : ℝ, A ≤ τ ∧ τ ≤ A + 2 * M ∧
      ∀ n : ℕ, 0 < n → n ≤ N → ‖(n : ℂ) ^ (-(I * τ)) - 1‖ < η := by
  classical
  set x : ℝ → (Fin N → ℂ) := fun t i => (((i.val + 1 : ℕ) : ℂ)) ^ (-(I * (t : ℂ))) with hx
  have hK : IsCompact (closedBall (0 : Fin N → ℂ) 1) := isCompact_closedBall 0 1
  have hmem : ∀ t : ℝ, x t ∈ closedBall (0 : Fin N → ℂ) 1 := by
    intro t
    rw [mem_closedBall_zero_iff, pi_norm_le_iff_of_nonneg zero_le_one]
    intro i
    simp only [hx]
    rw [norm_natCast_cpow_neg_I_mul (Nat.succ_pos _)]
  obtain ⟨t, -, ht, hcov⟩ := finite_cover_balls_of_compact hK (half_pos hη)
  set σc : (Fin N → ℂ) → ℝ := fun c =>
    if h : ∃ τ : ℝ, x τ ∈ ball c (η / 2) then h.choose else 0 with hσc
  have hσc_spec : ∀ c, (∃ τ : ℝ, x τ ∈ ball c (η / 2)) → x (σc c) ∈ ball c (η / 2) := by
    intro c h
    simp only [hσc, dif_pos h]
    exact h.choose_spec
  set M : ℝ := ∑ c ∈ ht.toFinset, |σc c| with hM
  have hM0 : 0 ≤ M := Finset.sum_nonneg fun c _ => abs_nonneg _
  have hσM : ∀ c ∈ t, |σc c| ≤ M := fun c hc =>
    Finset.single_le_sum (f := fun c => |σc c|) (fun c _ => abs_nonneg _)
      (ht.mem_toFinset.mpr hc)
  refine ⟨M, hM0, fun A => ?_⟩
  have hc : ∃ c ∈ t, x (A + M) ∈ ball c (η / 2) := by
    simpa using hcov (hmem (A + M))
  obtain ⟨c, hct, hcb⟩ := hc
  have hex : ∃ τ : ℝ, x τ ∈ ball c (η / 2) := ⟨_, hcb⟩
  have hcb2 := hσc_spec c hex
  set τc := σc c with hτc
  have hτM := abs_le.mp (hσM c hct)
  have hd : dist (x (A + M)) (x τc) < η := by
    calc dist (x (A + M)) (x τc) ≤ dist (x (A + M)) c + dist c (x τc) := dist_triangle _ _ _
      _ < η / 2 + η / 2 := by
          refine add_lt_add hcb ?_
          rw [dist_comm]; exact hcb2
      _ = η := add_halves η
  refine ⟨A + M - τc, by linarith [hτM.2], by linarith [hτM.1], fun n hn hnN => ?_⟩
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  have hcoord := dist_le_pi_dist (x (A + M)) (x τc) ⟨n - 1, by omega⟩
  have hcoord2 := lt_of_le_of_lt hcoord hd
  simp only [hx] at hcoord2
  rw [Nat.sub_add_cancel hn, dist_eq_norm] at hcoord2
  have hprod : (n : ℂ) ^ (-(I * ((A + M : ℝ) : ℂ))) =
      (n : ℂ) ^ (-(I * ((A + M - τc : ℝ) : ℂ))) * (n : ℂ) ^ (-(I * (τc : ℂ))) := by
    rw [← cpow_add _ _ hn']
    congr 1
    push_cast
    ring
  have hv : ‖(n : ℂ) ^ (-(I * (τc : ℂ)))‖ = 1 := norm_natCast_cpow_neg_I_mul hn τc
  have : ‖(n : ℂ) ^ (-(I * ((A + M - τc : ℝ) : ℂ))) - 1‖ =
      ‖(n : ℂ) ^ (-(I * ((A + M : ℝ) : ℂ))) - (n : ℂ) ^ (-(I * (τc : ℂ)))‖ := by
    have h1 : (n : ℂ) ^ (-(I * ((A + M : ℝ) : ℂ))) - (n : ℂ) ^ (-(I * (τc : ℂ))) =
        ((n : ℂ) ^ (-(I * ((A + M - τc : ℝ) : ℂ))) - 1) * (n : ℂ) ^ (-(I * (τc : ℂ))) := by
      rw [hprod]; ring
    rw [h1, norm_mul, hv, mul_one]
  rw [this]
  exact hcoord2

open LSeries in
/-- Truncation data for the Bohr estimate (copy of the argument of `M4.LSeries_almost_period`, with
the height left free): there are `M, η` such that every `τ` with `‖n^(-iτ) - 1‖ < η` for
`1 ≤ n ≤ M` is a `δ`-almost period of `LSeries f` uniformly on `σ ≤ Re s`. -/
theorem exists_near_one_radius {f : ℕ → ℂ} {σ : ℝ} (hf : LSeriesSummable f σ) {δ : ℝ}
    (hδ : 0 < δ) :
    ∃ (M : ℕ) (η : ℝ), 0 < η ∧ ∀ τ : ℝ,
      (∀ n : ℕ, 0 < n → n ≤ M → ‖(n : ℂ) ^ (-(I * τ)) - 1‖ < η) →
      ∀ s : ℂ, σ ≤ s.re → ‖LSeries f (s + I * τ) - LSeries f s‖ ≤ δ := by
  set g : ℕ → ℝ := fun n => ‖term f σ n‖ with hg
  have hgs : Summable g := hf.norm
  have hg0 : ∀ n, 0 ≤ g n := fun n => norm_nonneg _
  set S := ∑' n, g n with hSdef
  have hS : 0 ≤ S := tsum_nonneg hg0
  obtain ⟨M, hM⟩ : ∃ M, ∑' k, g (k + M) < δ / 4 :=
    ((tendsto_sum_nat_add g).eventually
      (gt_mem_nhds (by positivity : (0 : ℝ) < δ / 4))).exists
  set η := δ / (2 * (S + 1)) with hηdef
  have hη : 0 < η := by positivity
  refine ⟨M, η, hη, fun τ hnear s hs => ?_⟩
  have hre : (σ : ℂ).re ≤ s.re := by simpa using hs
  have hre' : (σ : ℂ).re ≤ (s + I * τ).re := by simpa using hs
  have hs1 : LSeriesSummable f s := hf.of_re_le_re hre
  have hs2 : LSeriesSummable f (s + I * τ) := hf.of_re_le_re hre'
  set F : ℕ → ℂ := fun n => term f (s + I * τ) n - term f s n with hFdef
  have hF : ∀ n, ‖F n‖ = ‖term f s n‖ * ‖(n : ℂ) ^ (-(I * τ)) - 1‖ := by
    intro n
    simp only [hFdef, term_add_I_mul, ← norm_mul]
    congr 1
    ring
  have hle : ∀ n, ‖term f s n‖ ≤ g n := fun n => norm_term_le_of_re_le_re f hre n
  have hFle2 : ∀ n, ‖F n‖ ≤ 2 * g n := by
    intro n
    rcases eq_or_ne n 0 with rfl | hn
    · simp [hFdef, hg]
    · rw [hF]
      have h2 : ‖(n : ℂ) ^ (-(I * τ)) - 1‖ ≤ 2 := by
        refine (norm_sub_le _ _).trans ?_
        rw [norm_natCast_cpow_neg_I_mul (Nat.pos_of_ne_zero hn), norm_one]
        norm_num
      nlinarith [hle n, norm_nonneg (term f s n), norm_nonneg ((n : ℂ) ^ (-(I * τ)) - 1)]
  have hFs : Summable (fun n => ‖F n‖) :=
    Summable.of_nonneg_of_le (fun _ => norm_nonneg _) hFle2 (hgs.mul_left 2)
  have hdiff : LSeries f (s + I * τ) - LSeries f s = ∑' n, F n :=
    (Summable.tsum_sub hs2 hs1).symm
  rw [hdiff]
  refine (norm_tsum_le_tsum_norm hFs).trans ?_
  rw [← hFs.sum_add_tsum_nat_add M]
  have hA : ∑ i ∈ Finset.range M, ‖F i‖ ≤ η * S := by
    calc ∑ i ∈ Finset.range M, ‖F i‖ ≤ ∑ i ∈ Finset.range M, η * g i := by
          refine Finset.sum_le_sum fun i hi => ?_
          rcases eq_or_ne i 0 with rfl | hi0
          · simp [hFdef]
            exact mul_nonneg hη.le (hg0 0)
          · rw [hF]
            have h1 := hnear i (Nat.pos_of_ne_zero hi0) (Finset.mem_range.mp hi).le
            nlinarith [hle i, norm_nonneg (term f s i), norm_nonneg ((i : ℂ) ^ (-(I * τ)) - 1)]
      _ = η * ∑ i ∈ Finset.range M, g i := (Finset.mul_sum _ _ _).symm
      _ ≤ η * S := mul_le_mul_of_nonneg_left (hgs.sum_le_tsum _ fun i _ => hg0 i) hη.le
  have hB : ∑' k, ‖F (k + M)‖ ≤ 2 * ∑' k, g (k + M) := by
    rw [← tsum_mul_left]
    exact Summable.tsum_le_tsum (fun k => hFle2 _) ((summable_nat_add_iff M).2 hFs)
      (((summable_nat_add_iff M).2 hgs).mul_left 2)
  have hηS : η * S ≤ δ / 2 := by
    rw [hηdef, div_mul_eq_mul_div, div_le_div_iff₀ (by positivity) (by norm_num)]
    nlinarith
  linarith

open LSeries in
/-- **Relatively dense almost periods.** For a series summable at the real point `σ` and `δ > 0`
there is `L ≥ 0` such that every window `[A, A + L]` contains a `δ`-almost period of `LSeries f`,
uniformly on `σ ≤ Re s`. -/
theorem LSeries_almost_period_window {f : ℕ → ℂ} {σ : ℝ} (hf : LSeriesSummable f σ) {δ : ℝ}
    (hδ : 0 < δ) :
    ∃ L : ℝ, 0 ≤ L ∧ ∀ A : ℝ, ∃ τ : ℝ, A ≤ τ ∧ τ ≤ A + L ∧
      ∀ s : ℂ, σ ≤ s.re → ‖LSeries f (s + I * τ) - LSeries f s‖ ≤ δ := by
  obtain ⟨N, η, hη, hN⟩ := exists_near_one_radius hf hδ
  obtain ⟨M, hM0, hM⟩ := exists_height_near_one_window N hη
  refine ⟨2 * M, by positivity, fun A => ?_⟩
  obtain ⟨τ, h1, h2, h3⟩ := hM A
  exact ⟨τ, h1, h2, hN τ h3⟩

open Filter Topology in
/-- **Relative density of the translated zeros.** Under the hypotheses of
`M4.LSeries_zeros_unbounded`, there is `L > 0` such that every window `[T, T + L]` contains the
imaginary part of a zero `s` of `LSeries f` with `|Re s - Re z0| < ε`. -/
theorem LSeries_zeros_relatively_dense {f : ℕ → ℂ} {σ1 : ℝ}
    (hA : AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re})
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
    ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + L ∧
      LSeries f s = 0 := by
  have hUc : IsPreconnected {z : ℂ | σ1 < z.re} := (convex_halfSpace_re_gt σ1).isPreconnected
  have hiso : ∀ᶠ z in 𝓝[≠] z0, LSeries f z ≠ 0 := by
    rcases (hA z0 hz0).eventually_eq_zero_or_eventually_ne_zero with h | h
    · exact absurd (hA.eqOn_zero_of_preconnected_of_eventuallyEq_zero hUc hz0 h hw) hw0
    · exact h
  obtain ⟨r, hr, hball⟩ := Metric.eventually_nhds_iff.mp (eventually_nhdsWithin_iff.mp hiso)
  set ρ := min (r / 2) (min ((z0.re - σ1) / 2) (ε / 2)) with hρdef
  have hρ : 0 < ρ := by
    have : 0 < z0.re - σ1 := by linarith
    positivity
  have hρr : ρ < r := by
    have := min_le_left (r / 2) (min ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hρσ : ρ < z0.re - σ1 := by
    have := (min_le_right (r / 2) _).trans (min_le_left ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hρε : ρ < ε := by
    have := (min_le_right (r / 2) _).trans (min_le_right ((z0.re - σ1) / 2) (ε / 2)); linarith
  have hre : ∀ z ∈ closedBall z0 ρ, z0.re - ρ ≤ z.re := by
    intro z hz
    have h1 := (Complex.abs_re_le_norm (z - z0)).trans (dist_eq_norm z z0 ▸ mem_closedBall.mp hz)
    rw [Complex.sub_re] at h1
    linarith [(abs_le.mp h1).1]
  have hU : ∀ z ∈ closedBall z0 ρ, σ1 < z.re := fun z hz => by linarith [hre z hz]
  have hsph : ∀ z ∈ sphere z0 ρ, LSeries f z ≠ 0 := by
    intro z hz
    refine hball (by rw [mem_sphere.mp hz]; exact hρr) ?_
    intro hzz
    rw [Set.mem_singleton_iff.mp hzz, mem_sphere, dist_self] at hz
    exact hρ.ne hz
  have hcont : ContinuousOn (fun z => ‖LSeries f z‖) (sphere z0 ρ) := fun z hz =>
    (hA z (hU z (sphere_subset_closedBall hz))).continuousAt.norm.continuousWithinAt
  obtain ⟨w1, hw1, hmin⟩ := (isCompact_sphere z0 ρ).exists_isMinOn
    (NormedSpace.sphere_nonempty.mpr hρ.le) hcont
  have hm : 0 < ‖LSeries f w1‖ := norm_pos_iff.mpr (hsph w1 hw1)
  obtain ⟨L0, hL0, hwin⟩ := LSeries_almost_period_window (hS (z0.re - ρ) (by linarith))
    (δ := ‖LSeries f w1‖ / 3) (by positivity)
  refine ⟨L0 + 2 * ρ, by linarith, fun T => ?_⟩
  obtain ⟨τ, hτ1, hτ2, hper⟩ := hwin (T - z0.im + ρ)
  have hdiff : DiffContOnCl ℂ (fun z => LSeries f (z + I * τ)) (ball z0 ρ) := by
    refine DifferentiableOn.diffContOnCl fun z hz => ?_
    rw [closure_ball z0 hρ.ne'] at hz
    have h1 : (z + I * τ) ∈ {z : ℂ | σ1 < z.re} := by
      show σ1 < (z + I * τ).re
      simpa using hU z hz
    exact ((hA _ h1).differentiableAt.comp z
      (differentiableAt_id.add_const (I * (τ : ℂ)))).differentiableWithinAt
  obtain ⟨z, hz, hfz⟩ := FrustratedOptimality.ZeroExist.exists_zero_of_approx_on_sphere
    (f := fun z => LSeries f (z + I * τ)) (g := LSeries f) (δ := ‖LSeries f w1‖ / 3) hdiff hρ
    (hper z0 (hre z0 (mem_closedBall_self hρ.le)))
    (fun z hz => hper z (hre z (sphere_subset_closedBall hz)))
    (fun z hz => by
      rw [h0, norm_zero]
      have := isMinOn_iff.mp hmin z hz
      linarith)
  have h1 := (Complex.abs_im_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
  rw [Complex.sub_im] at h1
  have h2 := abs_lt.mp h1
  refine ⟨z + I * τ, ?_, ?_, ?_, hfz⟩
  · have h1 := (Complex.abs_re_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
    rw [Complex.sub_re] at h1
    simp only [Complex.add_re, Complex.mul_re, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, sub_zero, add_zero, mul_zero]
    simpa using h1.trans hρε
  · simp only [Complex.add_im, Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, one_mul, mul_zero, zero_add]
    linarith
  · simp only [Complex.add_im, Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, one_mul, mul_zero, zero_add]
    linarith

/-- Summability at every real `σ > σ1` gives analyticity on `σ1 < Re s` (as in
`Harmonic.InfiniteZeros.analytic_of_summable`, re-proved to keep this file's imports minimal). -/
theorem analytic_of_summable' {f : ℕ → ℂ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ) :
    AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re} := by
  refine (LSeries_analyticOnNhd f).mono ?_
  intro z hz
  have hz' : σ1 < z.re := hz
  have h := (hS ((σ1 + z.re) / 2) (by linarith)).abscissaOfAbsConv_le
  show (LSeries.abscissaOfAbsConv f) < (z.re : EReal)
  refine lt_of_le_of_lt h ?_
  simp only [EReal.coe_lt_coe_iff]
  simp only [Complex.ofReal_re]
  linarith

/-- Generic form: analyticity discharged from the summability hypothesis. -/
theorem zeros_relatively_dense_generic {f : ℕ → ℂ} {σ1 : ℝ}
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) :
    ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, |s.re - z0.re| < ε ∧ T ≤ s.im ∧ s.im ≤ T + L ∧
      LSeries f s = 0 :=
  LSeries_zeros_relatively_dense (analytic_of_summable' hS) hS hz0 h0 hw hw0 hε

open FrustratedOptimality.Leech in
/-- Leech: zeros of `LSeries leechCoeff` within `δ` of the M3 zero's real part, in every window of
a fixed length `L` (relative density; `L` not explicit). -/
theorem leech_zeros_relatively_dense {δ : ℝ} (hδ : 0 < δ) :
    ∃ L : ℝ, 0 < L ∧ ∀ T : ℝ, ∃ s : ℂ, T ≤ s.im ∧ s.im ≤ T + L ∧ 12.384 - δ < s.re ∧
      s.re < 12.385 + δ ∧ LSeries leechCoeff s = 0 := by
  obtain ⟨z0, h1, h2, -, -, h0, -⟩ :=
    FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  have hε : 0 < min δ (1 / 100) := lt_min hδ (by norm_num)
  obtain ⟨L, hL, hT⟩ := LSeries_zeros_relatively_dense (σ1 := 12)
    FrustratedOptimality.Zero1.analytic_leech
    (fun σ hσ => leechCoeff_LSeriesSummable (by simpa using hσ)) (z0 := z0)
    (by linarith) h0 (w := (14 : ℂ)) (by norm_num)
    (FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re (by norm_num)) hε
  refine ⟨L, hL, fun T => ?_⟩
  obtain ⟨s, hs1, hs2, hs3, hs4⟩ := hT T
  have h3 := abs_lt.mp hs1
  have h4 := min_le_left δ (1 / 100)
  have h5 := min_le_right δ (1 / 100)
  exact ⟨s, hs2, hs3, by linarith [h3.1], by linarith [h3.2], hs4⟩

#print axioms exists_height_near_one_window
#print axioms exists_near_one_radius
#print axioms LSeries_almost_period_window
#print axioms LSeries_zeros_relatively_dense
#print axioms zeros_relatively_dense_generic
#print axioms leech_zeros_relatively_dense

end Harmonic.RelativeDensity
