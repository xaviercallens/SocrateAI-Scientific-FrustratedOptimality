/-
  LeechZeroExist.lean — Leech track, milestone R3 (existence of a zero from computable data).

  General part (any holomorphic `f` on a disk, no Leech content):

  * `exists_zero_of_norm_lt_on_sphere`: ‖f c‖ < ‖f z‖ on the circle ⇒ f has a zero in the open disk.
  * `exists_zero_of_approx_on_sphere`: the same, checked on an approximation `g` with error ≤ δ.
  * `exists_zero_of_linear_approx`: ‖f z − (b + a (z − c))‖ ≤ δ on the closed disk and
    2 (‖b‖ + δ) < ‖a‖ r.
  * `exists_unique_zero_of_deriv_approx` (simplified Newton, Banach fixed point): ‖f c‖ ≤ ε,
    ‖f' − a‖ ≤ K < ‖a‖ on the disk, ε ≤ (‖a‖ − K) r ⇒ exactly one zero in the closed disk, at
    distance ≤ ε / (‖a‖ − K) from c.
  * `exists_zero_of_deriv_approx`: strict version, zero in the open disk.
  * `exists_zero_of_second_deriv_bound`: ‖f c‖ ≤ ε, ‖f' c − a‖ ≤ η, ‖f''‖ ≤ M and
    ε < (‖a‖ − (M r + η)) r.

  Uniqueness is claimed only where stated (the Newton criterion). No count of zeros otherwise.

  Bridges: `leech_exists_zero_of_norm_lt_on_sphere` and `leech_exists_unique_zero_of_deriv_approx`
  apply these to `LSeries leechCoeff` on a disk inside Re s > 12, and return summability at the
  zero (`LSeries` is 0 where it diverges, so summability is part of the content).
  No numeric certificate for Leech is given here.

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechCoeff
import Mathlib.Analysis.Complex.AbsMax
import Mathlib.Analysis.Complex.CauchyIntegral
import Mathlib.Analysis.Analytic.IsolatedZeros
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.Calculus.DiffContOnCl
import Mathlib.Topology.MetricSpace.Contracting
import Mathlib.NumberTheory.LSeries.Deriv
import Mathlib.Topology.MetricSpace.ProperSpace.Lemmas

open Metric Set Filter Complex
open scoped Topology

namespace FrustratedOptimality.ZeroExist

variable {f g : ℂ → ℂ} {a b c : ℂ} {r δ ε η K M : ℝ}

/-- **Minimum modulus criterion.** If `f` is holomorphic on the open disk, continuous on its
closure, and `‖f c‖` is smaller than `‖f z‖` everywhere on the circle, then `f` vanishes somewhere
in the open disk. -/
theorem exists_zero_of_norm_lt_on_sphere (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (h : ∀ z ∈ sphere c r, ‖f c‖ < ‖f z‖) : ∃ z ∈ ball c r, f z = 0 := by
  have hcont : ContinuousOn f (closedBall c r) := closure_ball c hr.ne' ▸ hf.continuousOn
  have hnorm : ContinuousOn (fun z => ‖f z‖) (closedBall c r) :=
    continuous_norm.comp_continuousOn hcont
  obtain ⟨z, hz, hmin⟩ := (isCompact_closedBall c r).exists_isMinOn
    ⟨c, mem_closedBall_self hr.le⟩ hnorm
  have hle : ‖f z‖ ≤ ‖f c‖ := hmin (mem_closedBall_self hr.le)
  have hzb : z ∈ ball c r := by
    rcases (mem_closedBall.mp hz).lt_or_eq with h1 | h1
    · exact mem_ball.mpr h1
    · exact absurd (h z (mem_sphere.mpr h1)) (not_lt.mpr hle)
  have hloc : IsLocalMin (norm ∘ f) z :=
    hmin.isLocalMin (mem_of_superset (isOpen_ball.mem_nhds hzb) ball_subset_closedBall)
  have hd := hf.differentiableOn.eventually_differentiableAt (isOpen_ball.mem_nhds hzb)
  refine ⟨z, hzb, (eventually_eq_or_eq_zero_of_isLocalMin_norm hd hloc).resolve_left fun key => ?_⟩
  have h7 : ∃ᶠ w in 𝓝[≠] z, f w = f z :=
    (Filter.Eventually.filter_mono nhdsWithin_le_nhds key).frequently
  have han : AnalyticOnNhd ℂ f (ball c r) := hf.differentiableOn.analyticOnNhd isOpen_ball
  have h9 : EqOn f (fun _ => f z) (ball c r) :=
    han.eqOn_of_preconnected_of_frequently_eq analyticOnNhd_const
      (convex_ball c r).isPreconnected hzb h7
  have h10 : EqOn f (fun _ => f z) (closedBall c r) :=
    h9.of_subset_closure hcont continuousOn_const ball_subset_closedBall
      (closure_ball c hr.ne').symm.subset
  obtain ⟨w, hw⟩ : (sphere c r).Nonempty := NormedSpace.sphere_nonempty.mpr hr.le
  have h11 := h w hw
  rw [h10 (sphere_subset_closedBall hw)] at h11
  exact absurd h11 (not_lt.mpr hle)

/-- Certificate on an approximation: `g` is within `δ` of `f` at the centre and on the circle. -/
theorem exists_zero_of_approx_on_sphere (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (hc : ‖f c - g c‖ ≤ δ) (hs : ∀ z ∈ sphere c r, ‖f z - g z‖ ≤ δ)
    (h : ∀ z ∈ sphere c r, ‖g c‖ + 2 * δ < ‖g z‖) : ∃ z ∈ ball c r, f z = 0 := by
  refine exists_zero_of_norm_lt_on_sphere hf hr fun z hz => ?_
  have h1 : ‖f c‖ ≤ ‖g c‖ + δ := by
    linarith [norm_sub_norm_le (f c) (g c)]
  have h2 : ‖g z‖ - δ ≤ ‖f z‖ := by
    have := norm_sub_norm_le (g z) (f z)
    rw [norm_sub_rev] at this
    linarith [hs z hz]
  linarith [h z hz]

/-- Certificate with an affine approximation `b + a (z - c)` (value and slope), error `δ`. -/
theorem exists_zero_of_linear_approx (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (h : ∀ z ∈ closedBall c r, ‖f z - (b + a * (z - c))‖ ≤ δ)
    (hb : 2 * (‖b‖ + δ) < ‖a‖ * r) : ∃ z ∈ ball c r, f z = 0 := by
  refine exists_zero_of_approx_on_sphere (g := fun z => b + a * (z - c)) (δ := δ) hf hr
    (h c (mem_closedBall_self hr.le)) (fun z hz => h z (sphere_subset_closedBall hz))
    fun z hz => ?_
  have hz' : ‖a * (z - c)‖ = ‖a‖ * r := by
    rw [norm_mul, ← dist_eq_norm, mem_sphere.mp hz]
  have h1 : ‖a‖ * r - ‖b‖ ≤ ‖b + a * (z - c)‖ := by
    have := norm_sub_norm_le (a * (z - c)) (-b)
    rw [norm_neg, sub_neg_eq_add, add_comm (a * (z - c))] at this
    linarith
  simp only [sub_self, mul_zero, add_zero]
  linarith

/-- On the closed disk, `f` differs from the linear map of slope `a` by a `K`-Lipschitz map. -/
theorem norm_sub_sub_mul_le (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (hK : ∀ z ∈ ball c r, ‖deriv f z - a‖ ≤ K) {z w : ℂ} (hz : z ∈ closedBall c r)
    (hw : w ∈ closedBall c r) : ‖(f z - f w) - a * (z - w)‖ ≤ K * ‖z - w‖ := by
  have hcont : ContinuousOn f (closedBall c r) := closure_ball c hr.ne' ▸ hf.continuousOn
  set e : ℂ → ℂ := fun z => f z - a * z with he
  have hed : ∀ z ∈ ball c r, HasDerivAt e (deriv f z - a) z := by
    intro z hz
    have h1 := (hf.differentiableAt isOpen_ball hz).hasDerivAt
    have h2 : HasDerivAt (fun w => a * w) a z := by simpa using (hasDerivAt_id z).const_mul a
    exact h1.sub h2
  have hball : ∀ p ∈ ball c r ×ˢ ball c r, ‖e p.1 - e p.2‖ ≤ K * ‖p.1 - p.2‖ := fun p hp =>
    (convex_ball c r).norm_image_sub_le_of_norm_deriv_le (𝕜 := ℂ)
      (fun w hw => (hed w hw).differentiableAt)
      (fun w hw => by rw [(hed w hw).deriv]; exact hK w hw) hp.2 hp.1
  have hec : ContinuousOn e (closedBall c r) := hcont.sub (by fun_prop)
  have hcl : closure (ball c r ×ˢ ball c r) = closedBall c r ×ˢ closedBall c r := by
    rw [closure_prod_eq, closure_ball c hr.ne']
  have h1 : ‖e z - e w‖ ≤ K * ‖z - w‖ := by
    refine le_on_closure (s := ball c r ×ˢ ball c r) (f := fun p : ℂ × ℂ => ‖e p.1 - e p.2‖)
      (g := fun p : ℂ × ℂ => K * ‖p.1 - p.2‖) hball ?_ (by fun_prop) (x := (z, w)) ?_
    · rw [hcl]
      exact continuous_norm.comp_continuousOn
        ((hec.comp continuousOn_fst Set.mapsTo_fst_prod).sub
          (hec.comp continuousOn_snd Set.mapsTo_snd_prod))
    · rw [hcl]; exact ⟨hz, hw⟩
  have h2 : e z - e w = (f z - f w) - a * (z - w) := by simp only [he]; ring
  rwa [h2] at h1

/-- **Newton–Kantorovich (simplified Newton) criterion.** If `‖f c‖ ≤ ε`, `‖f' - a‖ ≤ K < ‖a‖` on
the open disk and `ε ≤ (‖a‖ - K) r`, then `f` has exactly one zero in the closed disk, and that
zero is within `ε / (‖a‖ - K)` of the centre. -/
theorem exists_unique_zero_of_deriv_approx (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (hc : ‖f c‖ ≤ ε) (hK : ∀ z ∈ ball c r, ‖deriv f z - a‖ ≤ K) (hKa : K < ‖a‖)
    (h : ε ≤ (‖a‖ - K) * r) :
    ∃ z ∈ closedBall c r, f z = 0 ∧ ‖z - c‖ ≤ ε / (‖a‖ - K) ∧
      ∀ w ∈ closedBall c r, f w = 0 → w = z := by
  have hK0 : 0 ≤ K := (norm_nonneg _).trans (hK c (mem_ball_self hr))
  have ha0 : 0 < ‖a‖ := lt_of_le_of_lt hK0 hKa
  have ha : a ≠ 0 := norm_pos_iff.mp ha0
  have hgap : 0 < ‖a‖ - K := sub_pos.mpr hKa
  set T : ℂ → ℂ := fun z => z - f z / a with hT
  have hTd : ∀ z ∈ closedBall c r, ∀ w ∈ closedBall c r,
      ‖T z - T w‖ ≤ K / ‖a‖ * ‖z - w‖ := by
    intro z hz w hw
    have h1 : T z - T w = -(((f z - f w) - a * (z - w)) / a) := by
      simp only [hT]; field_simp; ring
    rw [h1, norm_neg, norm_div, div_mul_eq_mul_div]
    exact div_le_div_of_nonneg_right (norm_sub_sub_mul_le hf hr hK hz hw) ha0.le
  have hTc : ‖T c - c‖ ≤ ε / ‖a‖ := by
    have h1 : T c - c = -(f c / a) := by simp only [hT]; ring
    rw [h1, norm_neg, norm_div]
    exact div_le_div_of_nonneg_right hc ha0.le
  have hcm : c ∈ closedBall c r := mem_closedBall_self hr.le
  have hmaps : MapsTo T (closedBall c r) (closedBall c r) := by
    intro z hz
    rw [mem_closedBall, dist_eq_norm]
    have hzr : ‖z - c‖ ≤ r := by rw [← dist_eq_norm]; exact mem_closedBall.mp hz
    calc ‖T z - c‖ = ‖(T z - T c) + (T c - c)‖ := by ring_nf
      _ ≤ ‖T z - T c‖ + ‖T c - c‖ := norm_add_le _ _
      _ ≤ K / ‖a‖ * r + ε / ‖a‖ := add_le_add ((hTd z hz c hcm).trans
          (mul_le_mul_of_nonneg_left hzr (div_nonneg hK0 ha0.le))) hTc
      _ ≤ r := by
          rw [div_mul_eq_mul_div, ← add_div, div_le_iff₀ ha0]; linarith
  have hcontr : ContractingWith (K / ‖a‖).toNNReal (hmaps.restrict T _ _) := by
    refine ⟨Real.toNNReal_lt_one.mpr ((div_lt_one ha0).mpr hKa), ?_⟩
    refine LipschitzWith.of_dist_le_mul fun x y => ?_
    rw [Real.coe_toNNReal _ (div_nonneg hK0 ha0.le), Subtype.dist_eq, Subtype.dist_eq,
      dist_eq_norm, dist_eq_norm]
    exact hTd x x.2 y y.2
  obtain ⟨z, hz, hfix, -, -⟩ := hcontr.exists_fixedPoint' isClosed_closedBall.isComplete hmaps
    hcm (edist_ne_top _ _)
  have hz0 : f z = 0 := by
    have h1 : z - f z / a = z := hfix
    have h2 : f z / a = 0 := sub_eq_self.mp h1
    exact (div_eq_zero_iff.mp h2).resolve_right ha
  refine ⟨z, hz, hz0, ?_, fun w hw hw0 => ?_⟩
  · have h1 := norm_sub_sub_mul_le hf hr hK hz hcm
    rw [hz0, zero_sub] at h1
    have h2 := norm_sub_norm_le (a * (z - c)) (-f c)
    have h3 : ‖a * (z - c) - -f c‖ = ‖-f c - a * (z - c)‖ := norm_sub_rev _ _
    rw [h3, norm_neg, norm_mul] at h2
    rw [le_div_iff₀ hgap]
    nlinarith
  · have h1 := norm_sub_sub_mul_le hf hr hK hw hz
    rw [hz0, hw0, sub_zero, zero_sub, norm_neg, norm_mul] at h1
    have h2 : ‖w - z‖ ≤ 0 := by nlinarith [norm_nonneg (w - z)]
    exact sub_eq_zero.mp (norm_le_zero_iff.mp h2)

/-- Strict version: the zero lies in the open disk. -/
theorem exists_zero_of_deriv_approx (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (hc : ‖f c‖ ≤ ε) (hK : ∀ z ∈ ball c r, ‖deriv f z - a‖ ≤ K) (h : ε < (‖a‖ - K) * r) :
    ∃ z ∈ ball c r, f z = 0 := by
  have hgap : 0 < ‖a‖ - K :=
    pos_of_mul_pos_left (((norm_nonneg _).trans hc).trans_lt h) hr.le
  obtain ⟨z, -, hz0, hzc, -⟩ :=
    exists_unique_zero_of_deriv_approx hf hr hc hK (sub_pos.mp hgap) h.le
  refine ⟨z, ?_, hz0⟩
  rw [mem_ball, dist_eq_norm]
  refine hzc.trans_lt ?_
  rw [div_lt_iff₀ hgap, mul_comm]
  exact h

/-- Certificate from the value and derivative at the centre and a bound on `f''`:
`‖f c‖ ≤ ε`, `‖f' c - a‖ ≤ η`, `‖f''‖ ≤ M` on the open disk and `ε < (‖a‖ - (M r + η)) r`. -/
theorem exists_zero_of_second_deriv_bound (hf : DiffContOnCl ℂ f (ball c r)) (hr : 0 < r)
    (hc : ‖f c‖ ≤ ε) (ha : ‖deriv f c - a‖ ≤ η) (hM : ∀ z ∈ ball c r, ‖deriv (deriv f) z‖ ≤ M)
    (h : ε < (‖a‖ - (M * r + η)) * r) : ∃ z ∈ ball c r, f z = 0 := by
  refine exists_zero_of_deriv_approx (a := a) (K := M * r + η) hf hr hc (fun z hz => ?_) h
  have han : AnalyticOnNhd ℂ f (ball c r) := hf.differentiableOn.analyticOnNhd isOpen_ball
  have hM0 : 0 ≤ M := (norm_nonneg _).trans (hM c (mem_ball_self hr))
  have h1 : ‖deriv f z - deriv f c‖ ≤ M * ‖z - c‖ :=
    (convex_ball c r).norm_image_sub_le_of_norm_deriv_le (𝕜 := ℂ)
      (fun w hw => (han.deriv w hw).differentiableAt) hM (mem_ball_self hr) hz
  have h2 : ‖z - c‖ ≤ r := by rw [← dist_eq_norm]; exact (mem_ball.mp hz).le
  calc ‖deriv f z - a‖ = ‖(deriv f z - deriv f c) + (deriv f c - a)‖ := by ring_nf
    _ ≤ ‖deriv f z - deriv f c‖ + ‖deriv f c - a‖ := norm_add_le _ _
    _ ≤ M * r + η := add_le_add (h1.trans (mul_le_mul_of_nonneg_left h2 hM0)) ha

/-! ### Non-vacuity: the hypotheses can be met, on a function with no rational zero -/

/-- `z² - 2` has a zero within `1/4` of `3/2`, from `‖f c‖ ≤ 1/4`, `‖f' - 3‖ ≤ 1/2`. -/
theorem nonvacuity_sq_sub_two : ∃ z ∈ ball (3 / 2 : ℂ) (1 / 4), z ^ 2 - 2 = 0 := by
  have hd : ∀ z : ℂ, HasDerivAt (fun z : ℂ => z ^ 2 - 2) (2 * z) z := fun z => by
    simpa using (hasDerivAt_pow 2 z).sub_const 2
  refine exists_zero_of_deriv_approx (f := fun z : ℂ => z ^ 2 - 2) (a := 3) (ε := 1 / 4)
    (K := 1 / 2) (Differentiable.diffContOnCl fun z => (hd z).differentiableAt) (by norm_num)
    (by norm_num) (fun z hz => ?_) (by norm_num)
  rw [(hd z).deriv, show 2 * z - 3 = 2 * (z - 3 / 2) by ring, norm_mul, Complex.norm_two]
  rw [mem_ball, dist_eq_norm] at hz
  linarith

/-- The affine certificate on a non-real zero: `z² + 2` has a zero within `1/4` of `3i/2`. -/
theorem nonvacuity_sq_add_two : ∃ z ∈ ball (3 / 2 * I : ℂ) (1 / 4), z ^ 2 + 2 = 0 := by
  refine exists_zero_of_linear_approx (f := fun z : ℂ => z ^ 2 + 2) (a := 3 * I) (b := -(1 / 4))
    (δ := 1 / 16) (Differentiable.diffContOnCl (by fun_prop)) (by norm_num) (fun z hz => ?_)
    (by norm_num)
  have e : z ^ 2 + 2 - (-(1 / 4) + 3 * I * (z - 3 / 2 * I)) = (z - 3 / 2 * I) ^ 2 := by
    linear_combination (9 / 4 : ℂ) * Complex.I_sq
  rw [e, norm_pow]
  rw [mem_closedBall, dist_eq_norm] at hz
  calc ‖z - 3 / 2 * I‖ ^ 2 ≤ (1 / 4) ^ 2 := pow_le_pow_left₀ (norm_nonneg _) hz 2
    _ = 1 / 16 := by norm_num

end FrustratedOptimality.ZeroExist

namespace FrustratedOptimality.Leech

open FrustratedOptimality.ZeroExist

/-- A disk inside `Re s > 12`: the Leech series is holomorphic up to its boundary. -/
theorem leech_LSeries_diffContOnCl {c : ℂ} {r : ℝ} (hr : 0 < r) (h12 : 12 < c.re - r) :
    DiffContOnCl ℂ (LSeries leechCoeff) (ball c r) := by
  refine DifferentiableOn.diffContOnCl ?_
  rw [closure_ball c hr.ne']
  refine (LSeries_differentiableOn leechCoeff).mono fun z hz => ?_
  have h1 : c.re - z.re ≤ r := by
    rw [mem_closedBall, dist_comm, dist_eq_norm] at hz
    have := (re_le_norm (c - z)).trans hz
    simpa using this
  obtain ⟨x, hx1, hx2⟩ := exists_between h12
  have h2 : LSeries.abscissaOfAbsConv leechCoeff ≤ (x : EReal) := by
    have := (leechCoeff_LSeriesSummable (s := (x : ℂ)) (by simpa using hx1)).abscissaOfAbsConv_le
    simpa using this
  exact h2.trans_lt (EReal.coe_lt_coe_iff.mpr (by linarith))

/-- Zero criterion for the Leech Dirichlet series on a disk inside `Re s > 12`; the series
converges at the zero. -/
theorem leech_exists_zero_of_norm_lt_on_sphere {c : ℂ} {r : ℝ} (hr : 0 < r) (h12 : 12 < c.re - r)
    (h : ∀ z ∈ sphere c r, ‖LSeries leechCoeff c‖ < ‖LSeries leechCoeff z‖) :
    ∃ z ∈ ball c r, LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z := by
  obtain ⟨z, hz, h0⟩ := exists_zero_of_norm_lt_on_sphere (leech_LSeries_diffContOnCl hr h12) hr h
  refine ⟨z, hz, h0, leechCoeff_LSeriesSummable ?_⟩
  have h1 : c.re - z.re ≤ r := by
    rw [mem_ball, dist_comm, dist_eq_norm] at hz
    have := (re_le_norm (c - z)).trans hz.le
    simpa using this
  linarith

/-- Newton–Kantorovich criterion for the Leech Dirichlet series on a disk inside `Re s > 12`:
exactly one zero in the closed disk, with its distance to the centre; the series converges there. -/
theorem leech_exists_unique_zero_of_deriv_approx {c a : ℂ} {r ε K : ℝ} (hr : 0 < r)
    (h12 : 12 < c.re - r) (hc : ‖LSeries leechCoeff c‖ ≤ ε)
    (hK : ∀ z ∈ ball c r, ‖deriv (LSeries leechCoeff) z - a‖ ≤ K) (hKa : K < ‖a‖)
    (h : ε ≤ (‖a‖ - K) * r) :
    ∃ z ∈ closedBall c r, LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧
      ‖z - c‖ ≤ ε / (‖a‖ - K) ∧ ∀ w ∈ closedBall c r, LSeries leechCoeff w = 0 → w = z := by
  obtain ⟨z, hz, h0, hd, hu⟩ := exists_unique_zero_of_deriv_approx
    (leech_LSeries_diffContOnCl hr h12) hr hc hK hKa h
  refine ⟨z, hz, h0, leechCoeff_LSeriesSummable ?_, hd, hu⟩
  have h1 : c.re - z.re ≤ r := by
    rw [mem_closedBall, dist_comm, dist_eq_norm] at hz
    have := (re_le_norm (c - z)).trans hz
    simpa using this
  linarith

end FrustratedOptimality.Leech
