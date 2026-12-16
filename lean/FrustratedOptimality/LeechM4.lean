/-
  LeechM4.lean — Leech track, milestone M4 (`lean/ROADMAP_LEECH.md`, `lean/LEECH_TOOLS.md` §2):
  infinitely many zeros of `LSeries leechCoeff` just right of the abscissa Re s = 12.

  Route (Bohr 1922 almost periodicity + one known zero, as in Davenport–Heilbronn 1936 and
  Nakamura–Pańkowski, J. Math. Anal. Appl. 433 (2016), Cor. 1.6, but with the minimum-modulus
  criterion of `LeechZeroExist.lean` in place of Rouché and homogeneous pigeonhole in place of
  Kronecker):

  * `exists_pow_near_one`: finitely many unit complex numbers have a common power q ≥ 1 within η
    of 1 (pigeonhole on a finite cover of the compact unit polydisc).
  * `exists_height_near_one`: heights τ = qT ≥ T with ‖n^(−iτ) − 1‖ < η for 1 ≤ n ≤ N.
  * `LSeries_almost_period`: an L-series summable at the real point σ has arbitrarily high
    δ-almost periods, uniformly on σ ≤ Re s.
  * `LSeries_zeros_unbounded`: an L-series analytic and summable on σ1 < Re s, not identically 0
    there, with one zero z0, has zeros with |Re s − Re z0| < ε and arbitrarily large Im s.
  * Leech corollaries: zeros of `LSeries leechCoeff` with 12.384 − δ < Re s < 12.385 + δ (every
    δ > 0) and Im s > T (every T), from the M3 zero (`Zero1`) and M2d (`M2d`, Z ≠ 0 at Re s ≥ 13.412).

  `leechCoeff` is the σ-formula sequence of `LeechCoeff.lean`; the lattice meaning (M5) is not
  used. `LeechZeros.lean` (frozen F1.2, stated for `LeechZeros.a`) is not touched: matching the two
  is a human-gate decision. No density statement (≫ T zeros up to height T) is claimed; the heights
  given by the pigeonhole step are not bounded.

  Origin: candidate code of `lean/LEECH_M4_SCOUT.md` §4 (commit d4341e5), moved into the library
  with the Leech corollaries added. Numbers: `lean/LEECH_M4_BUDGET.md` (not used by the proof).

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import Mathlib
import FrustratedOptimality.LeechZero1
import FrustratedOptimality.LeechM2d

open Complex Metric

namespace FrustratedOptimality.M4

/-- Pigeonhole recurrence on the torus: finitely many unit complex numbers have a common
power `q ≥ 1` close to 1. -/
theorem exists_pow_near_one {N : ℕ} (w : Fin N → ℂ) (hw : ∀ i, ‖w i‖ = 1) {η : ℝ} (hη : 0 < η) :
    ∃ q : ℕ, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η := by
  have hK : IsCompact (closedBall (0 : Fin N → ℂ) 1) := isCompact_closedBall 0 1
  obtain ⟨t, -, ht, hcov⟩ := finite_cover_balls_of_compact hK (half_pos hη)
  have hmem : ∀ k : ℕ, (fun i => w i ^ k) ∈ closedBall (0 : Fin N → ℂ) 1 := by
    intro k
    rw [mem_closedBall_zero_iff, pi_norm_le_iff_of_nonneg zero_le_one]
    intro i
    rw [norm_pow, hw i, one_pow]
  have hc : ∀ k : ℕ, ∃ x ∈ t, (fun i => w i ^ k) ∈ ball x (η / 2) := fun k => by
    simpa using hcov (hmem k)
  choose c hct hcb using hc
  have := ht.to_subtype
  obtain ⟨k, l, hkl, heq⟩ :=
    Finite.exists_ne_map_eq_of_infinite (fun k : ℕ => (⟨c k, hct k⟩ : t))
  have heq' : c k = c l := congrArg Subtype.val heq
  have hd : ∀ a b : ℕ, c a = c b → dist (fun i => w i ^ a) (fun i => w i ^ b) < η := by
    intro a b hab
    calc dist (fun i => w i ^ a) (fun i => w i ^ b)
        ≤ dist (fun i => w i ^ a) (c a) + dist (c a) (fun i => w i ^ b) := dist_triangle _ _ _
      _ < η / 2 + η / 2 := by
          refine add_lt_add (hcb a) ?_
          rw [hab, dist_comm]; exact hcb b
      _ = η := add_halves η
  have key : ∀ a b : ℕ, a < b → dist (fun i => w i ^ a) (fun i => w i ^ b) < η →
      ∃ q : ℕ, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η := by
    intro a b hab h
    refine ⟨b - a, Nat.sub_pos_of_lt hab, fun i => ?_⟩
    have h1 : ‖w i ^ b - w i ^ a‖ < η := by
      rw [← dist_eq_norm, dist_comm]
      exact lt_of_le_of_lt (dist_le_pi_dist (fun i => w i ^ a) (fun i => w i ^ b) i) h
    have h2 : w i ^ b - w i ^ a = w i ^ a * (w i ^ (b - a) - 1) := by
      rw [mul_sub, ← pow_add, Nat.add_sub_cancel' hab.le, mul_one]
    rwa [h2, norm_mul, norm_pow, hw i, one_pow, one_mul] at h1
  rcases lt_or_gt_of_ne hkl with h | h
  · exact key k l h (hd k l heq')
  · exact key l k h (hd l k heq'.symm)

/-- `n ^ (-(I t))` has norm 1 for `n ≥ 1`. -/
theorem norm_natCast_cpow_neg_I_mul {n : ℕ} (hn : 0 < n) (t : ℝ) :
    ‖(n : ℂ) ^ (-(I * t))‖ = 1 := by
  rw [norm_natCast_cpow_of_pos hn]
  simp

/-- Multiples of a height: `n ^ (-(I (q t))) = (n ^ (-(I t))) ^ q`. -/
theorem natCast_cpow_neg_I_mul_nat (n q : ℕ) (t : ℝ) :
    (n : ℂ) ^ (-(I * ((q : ℂ) * t))) = ((n : ℂ) ^ (-(I * t))) ^ q := by
  rw [← cpow_nat_mul]
  congr 1
  ring

/-- Homogeneous simultaneous recurrence for `n ^ (-(I τ))`, `1 ≤ n ≤ N`, with `τ = q T ≥ T`. -/
theorem exists_height_near_one (N : ℕ) {T η : ℝ} (hT : 0 < T) (hη : 0 < η) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ n : ℕ, 0 < n → n ≤ N → ‖(n : ℂ) ^ (-(I * τ)) - 1‖ < η := by
  obtain ⟨q, hq, h⟩ := exists_pow_near_one (fun i : Fin N => ((i.val + 1 : ℕ) : ℂ) ^ (-(I * T)))
    (fun i => norm_natCast_cpow_neg_I_mul (Nat.succ_pos _) T) hη
  refine ⟨q * T, ?_, fun n hn hnN => ?_⟩
  · have : (1 : ℝ) ≤ q := by exact_mod_cast hq
    nlinarith
  · have := h ⟨n - 1, by omega⟩
    simp only at this
    rw [Nat.sub_add_cancel hn] at this
    rwa [Complex.ofReal_mul, Complex.ofReal_natCast, natCast_cpow_neg_I_mul_nat]

/-- G1: `‖n^(-(I t)) - 1‖ ≤ |t log n - 2π k|` for every integer `k`. -/
theorem norm_natCast_cpow_neg_I_mul_sub_one_le {n : ℕ} (hn : 0 < n) (t : ℝ) (k : ℤ) :
    ‖(n : ℂ) ^ (-(I * t)) - 1‖ ≤ |t * Real.log n - 2 * Real.pi * k| := by
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  have key : (n : ℂ) ^ (-(I * t)) = exp (I * ((2 * Real.pi * k - t * Real.log n : ℝ) : ℂ)) := by
    rw [cpow_def_of_ne_zero hn', ← Complex.ofReal_natCast,
      ← Complex.ofReal_log (Nat.cast_nonneg n)]
    have h2 : exp (k * (2 * Real.pi * I)) = 1 := Complex.exp_int_mul_two_pi_mul_I k
    rw [show I * (((2 * Real.pi * k - t * Real.log n : ℝ)) : ℂ)
        = ↑(Real.log n) * -(I * ↑t) + k * (2 * Real.pi * I) by push_cast; ring, exp_add, h2,
      mul_one]
  rw [key]
  refine Real.norm_exp_I_mul_ofReal_sub_one_le.trans ?_
  rw [Real.norm_eq_abs, abs_sub_comm]

open LSeries in
theorem term_add_I_mul (f : ℕ → ℂ) (s : ℂ) (τ : ℝ) (n : ℕ) :
    term f (s + I * τ) n = term f s n * (n : ℂ) ^ (-(I * τ)) := by
  rcases eq_or_ne n 0 with rfl | hn
  · simp
  · have hn' : (n : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr hn
    rw [term_of_ne_zero hn, term_of_ne_zero hn, cpow_add _ _ hn', cpow_neg, ← div_div,
      div_eq_mul_inv (f n / _)]

open LSeries Filter Topology in
/-- **Bohr almost periodicity (homogeneous form).** An L-series summable at the real point `σ`
has arbitrarily high `δ`-almost periods, uniformly on the closed half-plane `σ ≤ Re s`. -/
theorem LSeries_almost_period {f : ℕ → ℂ} {σ : ℝ} (hf : LSeriesSummable f σ) {δ : ℝ}
    (hδ : 0 < δ) {T : ℝ} (hT : 0 < T) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ s : ℂ, σ ≤ s.re → ‖LSeries f (s + I * τ) - LSeries f s‖ ≤ δ := by
  set g : ℕ → ℝ := fun n => ‖term f σ n‖ with hg
  have hgs : Summable g := hf.norm
  have hg0 : ∀ n, 0 ≤ g n := fun n => norm_nonneg _
  set S := ∑' n, g n with hSdef
  have hS : 0 ≤ S := tsum_nonneg hg0
  obtain ⟨M, hM⟩ : ∃ M, ∑' k, g (k + M) < δ / 4 :=
    ((tendsto_sum_nat_add g).eventually (gt_mem_nhds (by positivity : (0 : ℝ) < δ / 4))).exists
  set η := δ / (2 * (S + 1)) with hηdef
  have hη : 0 < η := by positivity
  obtain ⟨τ, hτ, hnear⟩ := exists_height_near_one M hT hη
  refine ⟨τ, hτ, fun s hs => ?_⟩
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

open Filter Topology in
/-- **Translation of one zero.** An L-series analytic on `σ1 < Re z`, summable at every real
`σ > σ1`, not identically zero there, with one zero `z0` in that half-plane, has zeros with real
part within `ε` of `Re z0` and arbitrarily large imaginary part. -/
theorem LSeries_zeros_unbounded {f : ℕ → ℂ} {σ1 : ℝ}
    (hA : AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re})
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0 := by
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
  obtain ⟨τ, hτ, hper⟩ := LSeries_almost_period (hS (z0.re - ρ) (by linarith))
    (δ := ‖LSeries f w1‖ / 3) (by positivity) (T := max 1 (T - z0.im + ρ))
    (lt_max_of_lt_left one_pos)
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
  refine ⟨z + I * τ, ?_, ?_, hfz⟩
  · have h1 := (Complex.abs_re_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
    rw [Complex.sub_re] at h1
    simp only [Complex.add_re, Complex.mul_re, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, zero_mul, sub_zero, add_zero, mul_zero]
    simpa using h1.trans hρε
  · have h1 := (Complex.abs_im_le_norm (z - z0)).trans_lt (dist_eq_norm z z0 ▸ mem_ball.mp hz)
    rw [Complex.sub_im] at h1
    have h2 := (abs_lt.mp h1).1
    have h3 : T - z0.im + ρ ≤ τ := (le_max_right _ _).trans hτ
    simp only [Complex.add_im, Complex.mul_im, Complex.I_re, Complex.I_im, Complex.ofReal_re,
      Complex.ofReal_im, one_mul, mul_zero, zero_add]
    linarith

open FrustratedOptimality.Leech in
/-- M4 on the σ-formula series, coarse box (compare the frozen F1.2, which is stated for
`LeechZeros.a`): zeros with `12.36 < Re s < 12.41` and arbitrarily large imaginary part. -/
theorem leech_LSeries_zeros_unbounded (T : ℝ) :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ T < s.im ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s := by
  obtain ⟨z0, h1, h2, -, -, h0, -⟩ := FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  obtain ⟨s, hs1, hs2, hs3⟩ := LSeries_zeros_unbounded (σ1 := 12)
    FrustratedOptimality.Zero1.analytic_leech
    (fun σ hσ => leechCoeff_LSeriesSummable (by simpa using hσ)) (z0 := z0)
    (by linarith) h0 (w := (14 : ℂ)) (by norm_num)
    (FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re (by norm_num))
    (ε := 0.024) (by norm_num) T
  have h3 := abs_lt.mp hs1
  refine ⟨s, by linarith [h3.1], by linarith [h3.2], hs2, hs3,
    leechCoeff_LSeriesSummable (by linarith [h3.1])⟩


open FrustratedOptimality.Leech in
/-- **M4, main statement.** For every `δ > 0` and every height `T`, `LSeries leechCoeff` has a
zero `s` with `12.384 - δ < Re s < 12.385 + δ` and `Im s > T`, where the series converges
absolutely. (The strip is the real-part window of the M3 zero, widened by `δ`.) -/
theorem leech_LSeries_zeros_near_M3_unbounded {δ : ℝ} (hδ : 0 < δ) (T : ℝ) :
    ∃ s : ℂ, T < s.im ∧ 12.384 - δ < s.re ∧ s.re < 12.385 + δ ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s := by
  obtain ⟨z0, h1, h2, -, -, h0, -⟩ := FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  have hε : 0 < min δ (1 / 100) := lt_min hδ (by norm_num)
  obtain ⟨s, hs1, hs2, hs3⟩ := LSeries_zeros_unbounded (σ1 := 12)
    FrustratedOptimality.Zero1.analytic_leech
    (fun σ hσ => leechCoeff_LSeriesSummable (by simpa using hσ)) (z0 := z0)
    (by linarith) h0 (w := (14 : ℂ)) (by norm_num)
    (FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re (by norm_num))
    hε T
  have h3 := abs_lt.mp hs1
  have h4 := min_le_left δ (1 / 100)
  have h5 := min_le_right δ (1 / 100)
  refine ⟨s, hs2, by linarith [h3.1], by linarith [h3.2], hs3,
    leechCoeff_LSeriesSummable (by linarith [h3.1])⟩

open FrustratedOptimality.Leech in
/-- M4 with `δ = 1/1000`: zeros with `12.383 < Re s < 12.386` above every height. -/
theorem leech_LSeries_zeros_unbounded_fine (T : ℝ) :
    ∃ s : ℂ, T < s.im ∧ 12.383 < s.re ∧ s.re < 12.386 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s := by
  obtain ⟨s, h1, h2, h3, h4, h5⟩ :=
    leech_LSeries_zeros_near_M3_unbounded (δ := 1 / 1000) (by norm_num) T
  exact ⟨s, h1, by linarith, by linarith, h4, h5⟩

open FrustratedOptimality.Leech in
/-- The F1.2 shape (`∀ T, ∃ s, 12.36 < s.re ∧ T < s.im ∧ LSeries a s = 0`) with
`a := leechCoeff`. F1.2 itself is stated for `LeechZeros.a` and is not touched here. -/
theorem leech_zeta_infinitely_many_zeros_beyond_abscissa_leechCoeff :
    ∀ T : ℝ, ∃ s : ℂ, 12.36 < s.re ∧ T < s.im ∧ LSeries leechCoeff s = 0 := by
  intro T
  obtain ⟨s, h1, h2, -, h4, -⟩ := leech_LSeries_zeros_unbounded_fine T
  exact ⟨s, by linarith, h1, h4⟩

open FrustratedOptimality.Leech in
/-- "Infinitely many" as a set statement: the zeros of `LSeries leechCoeff` with
`12.383 < Re s < 12.386` (all of them points of absolute convergence) form an infinite set. -/
theorem leech_LSeries_zeros_infinite :
    {s : ℂ | 12.383 < s.re ∧ s.re < 12.386 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s}.Infinite := by
  intro hfin
  obtain ⟨T, hT⟩ := (hfin.image Complex.im).bddAbove
  obtain ⟨s, h1, h2, h3, h4, h5⟩ := leech_LSeries_zeros_unbounded_fine T
  have := hT (Set.mem_image_of_mem Complex.im ⟨h2, h3, h4, h5⟩)
  linarith

end FrustratedOptimality.M4
