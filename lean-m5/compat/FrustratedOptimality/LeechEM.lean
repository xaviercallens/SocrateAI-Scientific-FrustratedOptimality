/-
  LeechEM.lean — Leech track, milestone R2: Euler–Maclaurin for `riemannZeta` with an explicit,
  fully quantified remainder bound.

  Main theorem `norm_riemannZeta_sub_emMain_le`: for `m ≥ 1`, `N ≥ 1`, `w ≠ 1` and
  `Re w > 1 - 2m` (in particular for every `Re w > 0`),

    ‖ζ(w) − emMain w N (2m)‖ ≤ ‖w (w+1) ⋯ (w+2m−1)‖ · |B_{2m}| / (2m)! · N^(1 − Re w − 2m) / (Re w + 2m − 1),

  where `emMain w N K = Σ_{1≤n<N} n^(−w) + N^(1−w)/(w−1) + N^(−w)/2
                        + Σ_{1≤j<K} w (w+1) ⋯ (w+j−1) · B_{j+1}/(j+1)! · N^(−w−j)`.

  Proof: integration by parts on each interval `[n, n+1]` against Bernoulli polynomials for
  `Re w > 1`; the bound `|B_{2m}(t)| ≤ |B_{2m}|` on `[0,1]` comes from the cosine series; the
  extension to `Re w > 1 − 2m` uses the identity theorem applied to `riemannZeta₁`.

  No Leech content. STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import Mathlib.NumberTheory.ZetaValues
import Mathlib.NumberTheory.LSeries.RiemannZeta
import Mathlib.NumberTheory.Harmonic.ZetaAsymp
import Mathlib.Analysis.SpecialFunctions.ImproperIntegrals
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.Calculus.ParametricIntervalIntegral
import Mathlib.Analysis.Complex.LocallyUniformLimit
import Mathlib.Analysis.Analytic.Uniqueness

open Complex MeasureTheory Set Filter
open scoped Topology Real

namespace FrustratedOptimality.EM

/-- Rising factorial `w (w+1) ⋯ (w+k−1)`. -/
noncomputable def poch (w : ℂ) (k : ℕ) : ℂ := ∏ i ∈ Finset.range k, (w + i)

/-- The `j`-th Euler–Maclaurin correction term. -/
noncomputable def emTerm (w : ℂ) (N j : ℕ) : ℂ :=
  poch w j * (bernoulli (j + 1) : ℂ) / (j + 1).factorial * (N : ℂ) ^ (-w - j)

/-- The computable main term: finite sum, integral term, half term and `K − 1` corrections. -/
noncomputable def emMain (w : ℂ) (N K : ℕ) : ℂ :=
  (∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w)) + (N : ℂ) ^ (1 - w) / (w - 1)
    + (N : ℂ) ^ (-w) / 2 + ∑ j ∈ Finset.Ico 1 K, emTerm w N j

/-- The remainder on `[n, n+1]`. -/
noncomputable def emPiece (w : ℂ) (k n : ℕ) : ℂ :=
  poch w k / k.factorial *
    ∫ t in (0:ℝ)..1, (bernoulliFun k t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ (-w - k)

/-! ### Elementary facts -/

lemma nat_add_pos {n : ℕ} (hn : 1 ≤ n) {t : ℝ} (ht : 0 ≤ t) : (0:ℝ) < n + t := by
  have : (1:ℝ) ≤ n := by exact_mod_cast hn
  linarith

lemma continuousOn_cpow_add {n : ℕ} (hn : 1 ≤ n) (e : ℂ) :
    ContinuousOn (fun t : ℝ => (((n:ℝ) + t : ℝ) : ℂ) ^ e) (uIcc (0:ℝ) 1) := by
  intro t ht
  rw [uIcc_of_le zero_le_one] at ht
  exact ((continuousAt_ofReal_cpow_const _ e (Or.inr (nat_add_pos hn ht.1).ne')).comp
    (f := fun t : ℝ => (n:ℝ) + t) (by fun_prop)).continuousWithinAt

lemma hasDerivAt_cpow_add {n : ℕ} (hn : 1 ≤ n) (e : ℂ) {t : ℝ} (ht : 0 ≤ t) :
    HasDerivAt (fun t : ℝ => (((n:ℝ) + t : ℝ) : ℂ) ^ e)
      (e * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1)) t := by
  have hz : (((n:ℝ) + t : ℝ) : ℂ) ∈ slitPlane := ofReal_mem_slitPlane.mpr (nat_add_pos hn ht)
  have h2 := (Complex.hasStrictDerivAt_cpow_const (c := e) hz).hasDerivAt.comp_ofReal
    (z := (n:ℝ) + t)
  have h3 := h2.scomp t ((hasDerivAt_id t).const_add (n:ℝ))
  simpa [Function.comp_def] using h3

lemma poch_succ (w : ℂ) (k : ℕ) : poch w (k + 1) = poch w k * (w + k) :=
  Finset.prod_range_succ _ _

/-! ### Integration by parts on one interval -/

/-- Integration by parts raising the Bernoulli index. -/
lemma integral_bernoulli_parts {n : ℕ} (hn : 1 ≤ n) (e : ℂ) (k : ℕ) :
    ∫ t in (0:ℝ)..1, (bernoulliFun k t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ e
      = (bernoulliFun (k+1) 1 : ℂ) / (k+1) * (((n:ℝ) + 1 : ℝ) : ℂ) ^ e
        - (bernoulliFun (k+1) 0 : ℂ) / (k+1) * (((n:ℝ) + 0 : ℝ) : ℂ) ^ e
        - e / (k+1) * ∫ t in (0:ℝ)..1,
            (bernoulliFun (k+1) t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1) := by
  have hu : ∀ t ∈ uIcc (0:ℝ) 1, HasDerivAt (fun t : ℝ => (((n:ℝ) + t : ℝ) : ℂ) ^ e)
      (e * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1)) t := fun t ht => by
    rw [uIcc_of_le zero_le_one] at ht
    exact hasDerivAt_cpow_add hn e ht.1
  have hv : ∀ t ∈ uIcc (0:ℝ) 1, HasDerivAt
      (fun t : ℝ => (bernoulliFun (k+1) t : ℂ) / (k+1)) (bernoulliFun k t : ℂ) t := fun t _ => by
    have := (antideriv_bernoulliFun k t).ofReal_comp
    simpa using this
  have hu' : IntervalIntegrable (fun t : ℝ => e * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1)) volume 0 1 :=
    (continuousOn_const.mul (continuousOn_cpow_add hn (e - 1))).intervalIntegrable
  have hv' : IntervalIntegrable (fun t : ℝ => (bernoulliFun k t : ℂ)) volume 0 1 :=
    (continuous_ofReal.comp (continuous_bernoulliFun k)).intervalIntegrable _ _
  have key := intervalIntegral.integral_mul_deriv_eq_deriv_mul hu hv hu' hv'
  have hL : (∫ t in (0:ℝ)..1, (bernoulliFun k t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ e)
      = ∫ t in (0:ℝ)..1, (((n:ℝ) + t : ℝ) : ℂ) ^ e * (bernoulliFun k t : ℂ) :=
    intervalIntegral.integral_congr fun t _ => mul_comm _ _
  have hR : (∫ t in (0:ℝ)..1, e * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1)
        * ((bernoulliFun (k+1) t : ℂ) / (k+1)))
      = e / (k+1) * ∫ t in (0:ℝ)..1,
          (bernoulliFun (k+1) t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ (e - 1) := by
    rw [← intervalIntegral.integral_const_mul]
    exact intervalIntegral.integral_congr fun t _ => by ring
  rw [hL, key, hR]
  ring

/-- First step: trapezoidal rule with its remainder. -/
lemma integral_cpow_eq_trapezoid {n : ℕ} (hn : 1 ≤ n) (w : ℂ) :
    ∫ t in (0:ℝ)..1, (((n:ℝ) + t : ℝ) : ℂ) ^ (-w)
      = ((n : ℂ) ^ (-w) + ((n:ℂ) + 1) ^ (-w)) / 2 + emPiece w 1 n := by
  have key := integral_bernoulli_parts hn (-w) 0
  simp only [bernoulliFun_zero, ofReal_one, one_mul, zero_add, Nat.cast_zero, div_one,
    bernoulliFun_one] at key
  rw [key]
  simp only [emPiece, poch, Finset.prod_range_one, Nat.cast_zero, add_zero, Nat.factorial_one,
    Nat.cast_one, div_one, bernoulliFun_one]
  push_cast
  ring

/-- Step `k → k+1` of the Euler–Maclaurin expansion on `[n, n+1]`. -/
lemma emPiece_step {n : ℕ} (hn : 1 ≤ n) (w : ℂ) {k : ℕ} (hk : 1 ≤ k) :
    emPiece w k n = poch w k * (bernoulli (k + 1) : ℂ) / (k + 1).factorial
        * (((n:ℂ) + 1) ^ (-w - k) - (n : ℂ) ^ (-w - k)) + emPiece w (k+1) n := by
  have h1 : bernoulliFun (k+1) 1 = (bernoulli (k+1) : ℝ) := by
    rw [bernoulliFun_endpoints_eq_of_ne_one (by omega), bernoulliFun_eval_zero]
  have h0 : bernoulliFun (k+1) 0 = (bernoulli (k+1) : ℝ) := bernoulliFun_eval_zero _
  have he : -w - (k:ℂ) - 1 = -w - ((k+1 : ℕ) : ℂ) := by push_cast; ring
  unfold emPiece
  rw [integral_bernoulli_parts hn, h1, h0, he, poch_succ, Nat.factorial_succ k]
  push_cast
  have hf : ((k.factorial : ℕ) : ℂ) ≠ 0 := by exact_mod_cast k.factorial_ne_zero
  have hk1 : (k:ℂ) + 1 ≠ 0 := by exact_mod_cast (Nat.succ_ne_zero k)
  field_simp
  ring

/-! ### Bounds -/

/-- `|B_{2m}(t)| ≤ |B_{2m}|` on `[0,1]`. -/
lemma abs_bernoulliFun_two_mul_le {m : ℕ} (hm : m ≠ 0) {t : ℝ} (ht : t ∈ Icc (0:ℝ) 1) :
    |bernoulliFun (2*m) t| ≤ |(bernoulli (2*m) : ℝ)| := by
  have h0 : (0:ℝ) ∈ Icc (0:ℝ) 1 := ⟨le_rfl, zero_le_one⟩
  have Ht := hasSum_one_div_nat_pow_mul_cos hm ht
  have H0 := hasSum_one_div_nat_pow_mul_cos hm h0
  simp only [mul_zero, Real.cos_zero, mul_one] at H0
  set c : ℝ := (-1 : ℝ) ^ (m + 1) * (2 * π) ^ (2 * m) / 2 / (2 * m).factorial with hc
  have hc0 : c ≠ 0 := by
    rw [hc]
    have : (2 * π) ≠ 0 := by positivity
    have hf : (((2*m).factorial : ℕ) : ℝ) ≠ 0 := by exact_mod_cast (2*m).factorial_ne_zero
    exact div_ne_zero (div_ne_zero (mul_ne_zero (pow_ne_zero _ (by norm_num))
      (pow_ne_zero _ this)) two_ne_zero) hf
  have e1 : (Polynomial.map (algebraMap ℚ ℝ) (Polynomial.bernoulli (2 * m))).eval t
      = bernoulliFun (2*m) t := rfl
  have e2 : (Polynomial.map (algebraMap ℚ ℝ) (Polynomial.bernoulli (2 * m))).eval 0
      = (bernoulli (2*m) : ℝ) := by
    rw [← bernoulliFun_eval_zero]; rfl
  rw [e1] at Ht
  rw [e2] at H0
  have hb : ∀ n : ℕ, ‖1 / (n : ℝ) ^ (2 * m) * Real.cos (2 * π * n * t)‖
      ≤ 1 / (n : ℝ) ^ (2 * m) := fun n => by
    rw [norm_mul, Real.norm_of_nonneg (by positivity), Real.norm_eq_abs]
    exact mul_le_of_le_one_right (by positivity) (Real.abs_cos_le_one _)
  have hle := tsum_of_norm_bounded H0 hb
  rw [Ht.tsum_eq, Real.norm_eq_abs] at hle
  have h2 : |c * bernoulliFun (2*m) t| ≤ |c * (bernoulli (2*m) : ℝ)| := hle.trans (le_abs_self _)
  rw [abs_mul, abs_mul] at h2
  exact le_of_mul_le_mul_left h2 (abs_pos.mpr hc0)

lemma intervalIntegrable_rpow_add {n : ℕ} (hn : 1 ≤ n) (p : ℝ) :
    IntervalIntegrable (fun t : ℝ => ((n:ℝ) + t) ^ p) volume 0 1 := by
  refine ContinuousOn.intervalIntegrable (ContinuousOn.rpow_const (by fun_prop) fun t ht => ?_)
  rw [uIcc_of_le zero_le_one] at ht
  exact Or.inl (nat_add_pos hn ht.1).ne'

/-- The integrals over `[0,1]` of `(N+i+t)^p` add up to an integral over `[N, N+M]`. -/
lemma sum_integral_rpow_add {N : ℕ} (hN : 1 ≤ N) (p : ℝ) (M : ℕ) :
    ∑ i ∈ Finset.range M, ∫ t in (0:ℝ)..1, (((N+i : ℕ):ℝ) + t) ^ p
      = ∫ x in (N:ℝ)..((N+M : ℕ):ℝ), x ^ p := by
  have hN0 : (0:ℝ) < N := by exact_mod_cast hN
  have h := intervalIntegral.sum_integral_adjacent_intervals (μ := volume)
    (f := fun x : ℝ => x ^ p) (a := fun i : ℕ => ((N+i : ℕ):ℝ)) (n := M) (fun k _ => by
      refine ContinuousOn.intervalIntegrable
        (ContinuousOn.rpow_const continuousOn_id fun x hx => Or.inl ?_)
      have h1 : ((N+k : ℕ):ℝ) ≤ ((N+(k+1) : ℕ):ℝ) := by exact_mod_cast (by omega : N+k ≤ N+(k+1))
      rw [uIcc_of_le h1] at hx
      have h2 : (N:ℝ) ≤ ((N+k : ℕ):ℝ) := by exact_mod_cast (by omega : N ≤ N+k)
      exact (lt_of_lt_of_le hN0 (h2.trans hx.1)).ne')
  simp only [add_zero] at h
  rw [← h]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [intervalIntegral.integral_comp_add_left (fun x : ℝ => x ^ p)]
  congr 1
  · push_cast; ring
  · push_cast; ring

/-- Summability of the unit integrals of `x^p`, `p < -1`, with the integral as bound. -/
lemma summable_integral_rpow {N : ℕ} (hN : 1 ≤ N) {p : ℝ} (hp : p < -1) :
    Summable (fun i : ℕ => ∫ t in (0:ℝ)..1, (((N+i : ℕ):ℝ) + t) ^ p) ∧
      ∑' i : ℕ, ∫ t in (0:ℝ)..1, (((N+i : ℕ):ℝ) + t) ^ p ≤ -(N:ℝ) ^ (p+1) / (p+1) := by
  have hN0 : (0:ℝ) < N := by exact_mod_cast hN
  have h0 : ∀ i : ℕ, 0 ≤ ∫ t in (0:ℝ)..1, (((N+i : ℕ):ℝ) + t) ^ p := fun i =>
    intervalIntegral.integral_nonneg zero_le_one fun t ht =>
      Real.rpow_nonneg (add_nonneg (Nat.cast_nonneg _) ht.1) _
  have hb : ∀ M, ∑ i ∈ Finset.range M, ∫ t in (0:ℝ)..1, (((N+i : ℕ):ℝ) + t) ^ p
      ≤ -(N:ℝ) ^ (p+1) / (p+1) := fun M => by
    have hle : (N:ℝ) ≤ ((N+M : ℕ):ℝ) := by exact_mod_cast (by omega : N ≤ N+M)
    rw [sum_integral_rpow_add hN, ← integral_Ioi_rpow_of_lt hp hN0,
      intervalIntegral.integral_of_le hle]
    refine setIntegral_mono_set (integrableOn_Ioi_rpow_of_lt hp hN0) ?_
      (ae_of_all _ fun _ hx => Ioc_subset_Ioi_self hx)
    exact (ae_restrict_iff' measurableSet_Ioi).mpr (Eventually.of_forall fun x hx =>
      Real.rpow_nonneg (hN0.trans hx).le _)
  exact ⟨summable_of_sum_range_le h0 hb, Real.tsum_le_of_sum_range_le h0 hb⟩

lemma norm_integral_bernoulli_le {n : ℕ} (hn : 1 ≤ n) (e : ℂ) (k : ℕ) {C : ℝ}
    (hC : ∀ t ∈ Icc (0:ℝ) 1, |bernoulliFun k t| ≤ C) :
    ‖∫ t in (0:ℝ)..1, (bernoulliFun k t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ e‖
      ≤ C * ∫ t in (0:ℝ)..1, ((n:ℝ) + t) ^ e.re := by
  rw [← intervalIntegral.integral_const_mul]
  refine intervalIntegral.norm_integral_le_of_norm_le zero_le_one
    (Eventually.of_forall fun t ht => ?_) ((intervalIntegrable_rpow_add hn _).const_mul C)
  have ht' : t ∈ Icc (0:ℝ) 1 := Ioc_subset_Icc_self ht
  rw [norm_mul, norm_real, Real.norm_eq_abs, norm_cpow_eq_rpow_re_of_pos (nat_add_pos hn ht'.1)]
  exact mul_le_mul_of_nonneg_right (hC t ht') (Real.rpow_nonneg (nat_add_pos hn ht'.1).le _)

lemma norm_emPiece_le {n : ℕ} (hn : 1 ≤ n) (w : ℂ) (k : ℕ) {C : ℝ}
    (hC : ∀ t ∈ Icc (0:ℝ) 1, |bernoulliFun k t| ≤ C) :
    ‖emPiece w k n‖ ≤ ‖poch w k‖ / k.factorial * C
      * ∫ t in (0:ℝ)..1, ((n:ℝ) + t) ^ (-w.re - k) := by
  have h := norm_integral_bernoulli_le hn (-w - k) k hC
  have he : (-w - (k:ℂ)).re = -w.re - k := by simp
  rw [he] at h
  unfold emPiece
  rw [norm_mul, norm_div, norm_natCast, mul_assoc (‖poch w k‖ / k.factorial)]
  exact mul_le_mul_of_nonneg_left h (by positivity)

/-- A crude bound of `|B_k(t)|` on `[0,1]` (only used to get summability). -/
lemma exists_bernoulliFun_bound (k : ℕ) : ∃ C : ℝ, 0 ≤ C ∧ ∀ t ∈ Icc (0:ℝ) 1,
    |bernoulliFun k t| ≤ C := by
  obtain ⟨C, hC⟩ := isCompact_Icc.exists_bound_of_continuousOn
    ((continuous_bernoulliFun k).continuousOn (s := Icc (0:ℝ) 1))
  refine ⟨C, ?_, fun t ht => by simpa using hC t ht⟩
  exact (norm_nonneg _).trans (hC 0 ⟨le_rfl, zero_le_one⟩)

lemma summable_emPiece {N : ℕ} (hN : 1 ≤ N) {w : ℂ} {k : ℕ} (hw : 1 < w.re + k) :
    Summable (fun i : ℕ => emPiece w k (N+i)) := by
  obtain ⟨C, _, hC⟩ := exists_bernoulliFun_bound k
  have hp : -w.re - (k:ℝ) < -1 := by linarith
  exact Summable.of_norm_bounded ((summable_integral_rpow hN hp).1.mul_left
    (‖poch w k‖ / k.factorial * C)) fun i => norm_emPiece_le (by omega) w k hC

/-- The tail of the remainder, with its explicit bound. -/
lemma norm_tsum_emPiece_le {N : ℕ} (hN : 1 ≤ N) {w : ℂ} {k : ℕ} (hw : 1 < w.re + k) {C : ℝ}
    (hC : ∀ t ∈ Icc (0:ℝ) 1, |bernoulliFun k t| ≤ C) :
    ‖∑' i : ℕ, emPiece w k (N+i)‖
      ≤ ‖poch w k‖ / k.factorial * C * ((N:ℝ) ^ (1 - w.re - k) / (w.re + k - 1)) := by
  have hp : -w.re - (k:ℝ) < -1 := by linarith
  obtain ⟨hs, hle⟩ := summable_integral_rpow hN hp
  have hC0 : 0 ≤ C := (abs_nonneg _).trans (hC 0 ⟨le_rfl, zero_le_one⟩)
  have hA : 0 ≤ ‖poch w k‖ / k.factorial * C := mul_nonneg (by positivity) hC0
  have h1 := tsum_of_norm_bounded (hs.hasSum.mul_left (‖poch w k‖ / k.factorial * C))
    (f := fun i => emPiece w k (N+i)) (fun i => norm_emPiece_le (by omega) w k hC)
  refine h1.trans (mul_le_mul_of_nonneg_left (hle.trans_eq ?_) hA)
  have e1 : -w.re - (k:ℝ) + 1 = 1 - w.re - k := by ring
  have e2 : (1 - w.re - (k:ℝ)) = -(w.re + k - 1) := by ring
  rw [e1, neg_div, ← div_neg]
  congr 1
  ring

/-! ### The identity for `Re w > 1` -/

lemma summable_natAdd_cpow (N : ℕ) {e : ℂ} (he : e.re < -1) :
    Summable (fun i : ℕ => ((N+i : ℕ) : ℂ) ^ e) := by
  have h : Summable (fun n : ℕ => (n : ℂ) ^ e) := by
    have h1 : 1 < (-e).re := by rw [neg_re]; linarith
    refine (summable_one_div_nat_cpow.mpr h1).congr fun n => ?_
    rw [cpow_neg, one_div, inv_inv]
  exact h.comp_injective (add_right_injective N)

lemma tsum_emPiece_step {N : ℕ} (hN : 1 ≤ N) {w : ℂ} (hw : 1 < w.re) {k : ℕ} (hk : 1 ≤ k) :
    ∑' i : ℕ, emPiece w k (N+i) = -emTerm w N k + ∑' i : ℕ, emPiece w (k+1) (N+i) := by
  have hk0 : (0:ℝ) ≤ k := Nat.cast_nonneg k
  have he : (-w - (k:ℂ)).re < -1 := by
    have : (-w - (k:ℂ)).re = -w.re - k := by simp
    rw [this]
    have : (1:ℝ) ≤ k := by exact_mod_cast hk
    linarith
  have hs := summable_natAdd_cpow N he
  have hs' : Summable (fun i : ℕ => ((N+(i+1) : ℕ) : ℂ) ^ (-w - (k:ℂ))) :=
    (summable_nat_add_iff (f := fun i : ℕ => ((N+i : ℕ) : ℂ) ^ (-w - (k:ℂ))) 1).mpr hs
  have htel : ∑' i : ℕ, (((N+(i+1) : ℕ) : ℂ) ^ (-w - (k:ℂ)) - ((N+i : ℕ) : ℂ) ^ (-w - (k:ℂ)))
      = -(N:ℂ) ^ (-w - (k:ℂ)) := by
    rw [hs'.tsum_sub hs, hs.tsum_eq_zero_add]
    simp only [add_zero]
    ring
  have hstep : ∀ i : ℕ, emPiece w k (N+i)
      = poch w k * (bernoulli (k + 1) : ℂ) / (k + 1).factorial
          * (((N+(i+1) : ℕ) : ℂ) ^ (-w - (k:ℂ)) - ((N+i : ℕ) : ℂ) ^ (-w - (k:ℂ)))
        + emPiece w (k+1) (N+i) := fun i => by
    rw [emPiece_step (by omega) w hk]
    push_cast
    rw [add_assoc]
  have hnext : Summable (fun i : ℕ => emPiece w (k+1) (N+i)) :=
    summable_emPiece hN (by push_cast; linarith)
  rw [tsum_congr hstep, ((hs'.sub hs).mul_left _).tsum_add hnext, tsum_mul_left, htel]
  unfold emTerm
  ring

lemma tsum_natAdd_cpow_eq_of_one_lt_re {N : ℕ} (hN : 1 ≤ N) {w : ℂ} (hw : 1 < w.re) :
    ∑' i : ℕ, ((N+i : ℕ) : ℂ) ^ (-w)
      = (N:ℂ) ^ (1 - w) / (w - 1) + (N:ℂ) ^ (-w) / 2 - ∑' i : ℕ, emPiece w 1 (N+i) := by
  have hN0 : (0:ℝ) < N := by exact_mod_cast hN
  have he : (-w).re < -1 := by rw [neg_re]; linarith
  have hs := summable_natAdd_cpow N he
  have hs' : Summable (fun i : ℕ => ((N+(i+1) : ℕ) : ℂ) ^ (-w)) :=
    (summable_nat_add_iff (f := fun i : ℕ => ((N+i : ℕ) : ℂ) ^ (-w)) 1).mpr hs
  have hp : Summable (fun i : ℕ => emPiece w 1 (N+i)) :=
    summable_emPiece hN (by push_cast; linarith)
  -- the unit integrals add up to the integral over `(N, ∞)`
  set I : ℕ → ℂ := fun i => ∫ t in (0:ℝ)..1, ((((N+i : ℕ):ℝ) + t : ℝ) : ℂ) ^ (-w) with hI
  have hIs : Summable I := by
    have hpr : -w.re < -1 := by linarith
    refine Summable.of_norm_bounded (summable_integral_rpow hN hpr).1 fun i => ?_
    refine intervalIntegral.norm_integral_le_of_norm_le zero_le_one
      (Eventually.of_forall fun t ht => ?_) (intervalIntegrable_rpow_add (by omega) _)
    rw [norm_cpow_eq_rpow_re_of_pos (nat_add_pos (by omega) ht.1.le), neg_re]
  have hIval : ∑' i, I i = (N:ℂ) ^ (1 - w) / (w - 1) := by
    have hint := integrableOn_Ioi_cpow_of_lt he hN0
    have hcast : Tendsto (fun M : ℕ => ((N+M : ℕ):ℝ)) atTop atTop :=
      tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat N |>.congr fun M => add_comm M N)
    have h1 := intervalIntegral_tendsto_integral_Ioi (N:ℝ) hint hcast
    have h2 : ∀ M, ∑ i ∈ Finset.range M, I i
        = ∫ x in (N:ℝ)..((N+M : ℕ):ℝ), (x:ℂ) ^ (-w) := fun M => by
      have h := intervalIntegral.sum_integral_adjacent_intervals (μ := volume)
        (f := fun x : ℝ => (x:ℂ) ^ (-w)) (a := fun i : ℕ => ((N+i : ℕ):ℝ)) (n := M)
        (fun k _ => by
          refine ContinuousOn.intervalIntegrable fun x hx => ?_
          have h1 : ((N+k : ℕ):ℝ) ≤ ((N+(k+1) : ℕ):ℝ) := by
            exact_mod_cast (by omega : N+k ≤ N+(k+1))
          rw [uIcc_of_le h1] at hx
          have h2 : (N:ℝ) ≤ ((N+k : ℕ):ℝ) := by exact_mod_cast (by omega : N ≤ N+k)
          exact (continuousAt_ofReal_cpow_const _ _
            (Or.inr (lt_of_lt_of_le hN0 (h2.trans hx.1)).ne')).continuousWithinAt)
      simp only [add_zero] at h
      rw [← h]
      refine Finset.sum_congr rfl fun i _ => ?_
      simp only [hI]
      rw [intervalIntegral.integral_comp_add_left (fun x : ℝ => (x:ℂ) ^ (-w))]
      congr 1
      · push_cast; ring
      · push_cast; ring
    have h3 := tendsto_nhds_unique hIs.hasSum.tendsto_sum_nat (h1.congr fun M => (h2 M).symm)
    rw [h3, integral_Ioi_cpow_of_lt he hN0]
    have e1 : -w + 1 = 1 - w := by ring
    have e2 : (1 - w) = -(w - 1) := by ring
    rw [e1, ofReal_natCast, neg_div, ← div_neg]
    congr 1
    ring
  have hstep : ∀ i, I i = (((N+i : ℕ) : ℂ) ^ (-w) + ((N+(i+1) : ℕ) : ℂ) ^ (-w)) / 2
      + emPiece w 1 (N+i) := fun i => by
    simp only [hI]
    rw [integral_cpow_eq_trapezoid (by omega) w]
    push_cast
    rw [add_assoc]
  have h4 : ∑' i, I i = ((∑' i : ℕ, ((N+i : ℕ) : ℂ) ^ (-w))
      + ∑' i : ℕ, ((N+(i+1) : ℕ) : ℂ) ^ (-w)) / 2 + ∑' i : ℕ, emPiece w 1 (N+i) := by
    rw [tsum_congr hstep, ((hs.add hs').div_const 2).tsum_add hp, tsum_div_const, hs.tsum_add hs']
  have h5 : ∑' i : ℕ, ((N+i : ℕ) : ℂ) ^ (-w)
      = (N:ℂ) ^ (-w) + ∑' i : ℕ, ((N+(i+1) : ℕ) : ℂ) ^ (-w) := by
    simpa only [add_zero] using hs.tsum_eq_zero_add
  rw [hIval] at h4
  linear_combination -h4 + (1/2 : ℂ) * h5

/-- Exact Euler–Maclaurin formula for `Re w > 1`. -/
theorem riemannZeta_eq_emMain_sub_of_one_lt_re {N K : ℕ} (hN : 1 ≤ N) (hK : 1 ≤ K) {w : ℂ}
    (hw : 1 < w.re) : riemannZeta w = emMain w N K - ∑' i : ℕ, emPiece w K (N+i) := by
  have hT : ∑' i : ℕ, emPiece w 1 (N+i)
      = -(∑ j ∈ Finset.Ico 1 K, emTerm w N j) + ∑' i : ℕ, emPiece w K (N+i) := by
    induction K, hK using Nat.le_induction with
    | base => simp
    | succ K hK ih =>
      rw [ih, tsum_emPiece_step hN hw hK, Finset.sum_Ico_succ_top hK]
      ring
  have hz : riemannZeta w = (∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w))
      + ∑' i : ℕ, ((N+i : ℕ) : ℂ) ^ (-w) := by
    have hs : Summable (fun n : ℕ => (n : ℂ) ^ (-w)) := by
      have he : (-w).re < -1 := by rw [neg_re]; linarith
      exact (summable_natAdd_cpow 0 he).congr fun i => by rw [zero_add]
    have h0 : ((0:ℕ):ℂ) ^ (-w) = 0 := by
      rw [Nat.cast_zero, zero_cpow (neg_ne_zero.mpr (ne_zero_of_one_lt_re hw))]
    have h1 : riemannZeta w = ∑' n : ℕ, (n : ℂ) ^ (-w) := by
      rw [zeta_eq_tsum_one_div_nat_cpow hw]
      exact tsum_congr fun n => by rw [cpow_neg, one_div]
    have h2 : ∑ n ∈ Finset.range N, (n : ℂ) ^ (-w) = ∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w) := by
      rw [Finset.range_eq_Ico, Finset.sum_eq_sum_Ico_succ_bot (by omega : 0 < N), h0, zero_add]
    rw [h1, ← hs.sum_add_tsum_nat_add N, h2]
    congr 1
    exact tsum_congr fun i => by rw [add_comm i N]
  rw [hz, tsum_natAdd_cpow_eq_of_one_lt_re hN hw, hT]
  unfold emMain
  ring

/-! ### Analytic continuation to `Re w > 1 - K` -/

lemma differentiable_emPiece {n : ℕ} (hn : 1 ≤ n) (k : ℕ) :
    Differentiable ℂ (fun w => emPiece w k n) := by
  intro w0
  unfold emPiece
  refine DifferentiableAt.mul (DifferentiableAt.div_const ?_ _) ?_
  · unfold poch
    fun_prop
  obtain ⟨C, hC0, hC⟩ := exists_bernoulliFun_bound k
  have hn1 : (1:ℝ) ≤ n := by exact_mod_cast hn
  set F : ℂ → ℝ → ℂ := fun w t => (bernoulliFun k t : ℂ) * (((n:ℝ) + t : ℝ) : ℂ) ^ (-w - k)
    with hF
  set F' : ℂ → ℝ → ℂ := fun w t => (bernoulliFun k t : ℂ) *
    ((((n:ℝ) + t : ℝ) : ℂ) ^ (-w - k) * Complex.log (((n:ℝ) + t : ℝ) : ℂ) * (-1)) with hF'
  have hcont : ∀ w : ℂ, ContinuousOn (F w) (uIcc (0:ℝ) 1) := fun w =>
    ((continuous_ofReal.comp (continuous_bernoulliFun k)).continuousOn).mul
      (continuousOn_cpow_add hn _)
  have hmeas : ∀ w : ℂ, AEStronglyMeasurable (F w) (volume.restrict (uIoc (0:ℝ) 1)) := fun w =>
    ((hcont w).mono uIoc_subset_uIcc).aestronglyMeasurable measurableSet_uIoc
  have hlog : ContinuousOn (fun t : ℝ => Complex.log (((n:ℝ) + t : ℝ) : ℂ)) (uIcc (0:ℝ) 1) := by
    refine ContinuousOn.clog (by fun_prop) fun t ht => ?_
    rw [uIcc_of_le zero_le_one] at ht
    exact ofReal_mem_slitPlane.mpr (nat_add_pos hn ht.1)
  have hcont' : ContinuousOn (F' w0) (uIcc (0:ℝ) 1) :=
    ((continuous_ofReal.comp (continuous_bernoulliFun k)).continuousOn).mul
      (((continuousOn_cpow_add hn _).mul hlog).mul continuousOn_const)
  have key := intervalIntegral.hasDerivAt_integral_of_dominated_loc_of_deriv_le
    (μ := volume) (a := (0:ℝ)) (b := 1) (F := F) (F' := F') (x₀ := w0)
    (s := Metric.ball w0 1) (bound := fun _ => C * (((n:ℝ)+1) ^ (|w0.re| + 1) * ((n:ℝ)+1)))
    (Metric.ball_mem_nhds _ one_pos) (Eventually.of_forall hmeas)
    ((hcont w0).intervalIntegrable)
    ((hcont'.mono uIoc_subset_uIcc).aestronglyMeasurable measurableSet_uIoc)
    (Eventually.of_forall fun t ht w hw => ?_) intervalIntegrable_const
    (Eventually.of_forall fun t ht w _ => ?_)
  · exact key.2.differentiableAt
  · rw [uIoc_of_le zero_le_one] at ht
    have hpos : (0:ℝ) < n + t := nat_add_pos hn ht.1.le
    have hx1 : (1:ℝ) ≤ n + t := by linarith [ht.1]
    have hx2 : (n:ℝ) + t ≤ n + 1 := by linarith [ht.2]
    have hre : (-w - (k:ℂ)).re ≤ |w0.re| + 1 := by
      have h1 : |w.re - w0.re| < 1 := by
        refine lt_of_le_of_lt ?_ (mem_ball_iff_norm.mp hw)
        simpa using abs_re_le_norm (w - w0)
      have h2 := (abs_lt.mp h1).1
      have h3 := neg_le_abs w0.re
      have h4 : (0:ℝ) ≤ k := Nat.cast_nonneg k
      have e : (-w - (k:ℂ)).re = -w.re - k := by simp
      rw [e]; linarith
    have hpow : ‖(((n:ℝ) + t : ℝ) : ℂ) ^ (-w - (k:ℂ))‖ ≤ ((n:ℝ)+1) ^ (|w0.re| + 1) := by
      rw [norm_cpow_eq_rpow_re_of_pos hpos]
      exact (Real.rpow_le_rpow_of_exponent_le hx1 hre).trans
        (Real.rpow_le_rpow hpos.le hx2 (by positivity))
    have hl : ‖Complex.log (((n:ℝ) + t : ℝ) : ℂ)‖ ≤ (n:ℝ)+1 := by
      rw [← ofReal_log hpos.le, norm_real, Real.norm_of_nonneg (Real.log_nonneg hx1)]
      exact (Real.log_le_self hpos.le).trans hx2
    simp only [hF', norm_mul, norm_neg, norm_one, mul_one, norm_real, Real.norm_eq_abs]
    exact mul_le_mul (hC t (Ioc_subset_Icc_self ht))
      (mul_le_mul hpow hl (norm_nonneg _) (by positivity)) (by positivity) hC0
  · rw [uIoc_of_le zero_le_one] at ht
    have hpos : (0:ℝ) < n + t := nat_add_pos hn ht.1.le
    have h1 : HasDerivAt (fun w : ℂ => -w - (k:ℂ)) (-1) w := by
      simpa using ((hasDerivAt_id w).neg).sub_const (k:ℂ)
    have h2 := h1.const_cpow (c := (((n:ℝ) + t : ℝ) : ℂ)) (Or.inl (ofReal_ne_zero.mpr hpos.ne'))
    exact h2.const_mul _

lemma differentiableOn_tsum_emPiece {N : ℕ} (hN : 1 ≤ N) (K : ℕ) :
    DifferentiableOn ℂ (fun w => ∑' i : ℕ, emPiece w K (N+i)) {w | 1 - (K:ℝ) < w.re} := by
  intro w0 hw0
  have hw0' : 1 - (K:ℝ) < w0.re := hw0
  set d : ℝ := (w0.re - (1 - K)) / 2 with hd
  have hd0 : 0 < d := by rw [hd]; linarith
  set R : ℝ := ‖w0‖ + 1 with hR
  set U : Set ℂ := {w | 1 - (K:ℝ) + d < w.re} ∩ Metric.ball 0 R with hU
  have hUo : IsOpen U := (isOpen_lt continuous_const continuous_re).inter Metric.isOpen_ball
  have hw0U : w0 ∈ U := by
    refine ⟨?_, ?_⟩
    · show 1 - (K:ℝ) + d < w0.re
      rw [hd]; linarith
    · rw [mem_ball_zero_iff, hR]; linarith
  obtain ⟨C, hC0, hC⟩ := exists_bernoulliFun_bound K
  have hp : -1 - d < -1 := by linarith
  set A : ℝ := (∏ i ∈ Finset.range K, (R + i)) / K.factorial * C with hA
  have hdiff : DifferentiableOn ℂ (fun w => ∑' i : ℕ, emPiece w K (N+i)) U := by
    refine differentiableOn_tsum_of_summable_norm
      ((summable_integral_rpow hN hp).1.mul_left A)
      (fun i => (differentiable_emPiece (by omega) K).differentiableOn) hUo fun i w hw => ?_
    have hn : 1 ≤ N + i := by omega
    refine (norm_emPiece_le hn w K hC).trans ?_
    have hpoch : ‖poch w K‖ ≤ ∏ i ∈ Finset.range K, (R + i) := by
      unfold poch
      rw [norm_prod]
      refine Finset.prod_le_prod₀ (fun j _ => norm_nonneg _) fun j _ => ?_
      refine (norm_add_le _ _).trans ?_
      rw [norm_natCast]
      have := mem_ball_zero_iff.mp hw.2
      linarith
    have hR0 : (0:ℝ) ≤ ∏ i ∈ Finset.range K, (R + i) := (norm_nonneg _).trans hpoch
    refine mul_le_mul ?_ ?_ ?_ ?_
    · rw [hA]
      gcongr
    · refine intervalIntegral.integral_mono_on zero_le_one (intervalIntegrable_rpow_add hn _)
        (intervalIntegrable_rpow_add hn _) fun t ht => ?_
      have h1 : (1:ℝ) ≤ ((N+i : ℕ):ℝ) + t := by
        have : (1:ℝ) ≤ ((N+i : ℕ):ℝ) := by exact_mod_cast hn
        linarith [ht.1]
      refine Real.rpow_le_rpow_of_exponent_le h1 ?_
      have : 1 - (K:ℝ) + d < w.re := hw.1
      linarith
    · exact intervalIntegral.integral_nonneg zero_le_one fun t ht =>
        Real.rpow_nonneg (add_nonneg (Nat.cast_nonneg _) ht.1) _
    · rw [hA]; positivity
  exact (hdiff.differentiableAt (hUo.mem_nhds hw0U)).differentiableWithinAt

/-- **Exact Euler–Maclaurin formula** for `Re w > 1 - K`, `w ≠ 1`. -/
theorem riemannZeta_eq_emMain_sub {N K : ℕ} (hN : 1 ≤ N) (hK : 1 ≤ K) {w : ℂ}
    (hw : 1 - (K:ℝ) < w.re) (hw1 : w ≠ 1) :
    riemannZeta w = emMain w N K - ∑' i : ℕ, emPiece w K (N+i) := by
  set U : Set ℂ := {w | 1 - (K:ℝ) < w.re} with hU
  have hUo : IsOpen U := isOpen_lt continuous_const continuous_re
  have hUc : Convex ℝ U := convex_halfSpace_re_gt _
  have hN0 : (N:ℂ) ≠ 0 := by exact_mod_cast (by omega : N ≠ 0)
  set H : ℂ → ℂ := fun w => (∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w)) + (N : ℂ) ^ (-w) / 2
    + (∑ j ∈ Finset.Ico 1 K, emTerm w N j) - ∑' i : ℕ, emPiece w K (N+i) with hH
  set g : ℂ → ℂ := fun w => riemannZeta₁ w - (N:ℂ) ^ (1 - w) - (w - 1) * H w with hg
  have hHd : DifferentiableOn ℂ H U := by
    have h1 : Differentiable ℂ (fun w : ℂ => ∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w)) := by
      refine Differentiable.fun_sum fun n hn => ?_
      have : (n:ℂ) ≠ 0 := by
        have := (Finset.mem_Ico.mp hn).1
        exact_mod_cast (by omega : n ≠ 0)
      exact differentiable_neg.const_cpow (Or.inl this)
    have h2 : Differentiable ℂ (fun w : ℂ => (N : ℂ) ^ (-w) / 2) :=
      (differentiable_neg.const_cpow (Or.inl hN0)).div_const 2
    have h3 : Differentiable ℂ (fun w : ℂ => ∑ j ∈ Finset.Ico 1 K, emTerm w N j) := by
      refine Differentiable.fun_sum fun j _ => ?_
      unfold emTerm poch
      refine Differentiable.mul (Differentiable.div_const (Differentiable.mul (by fun_prop)
        (differentiable_const _)) _) ?_
      exact (differentiable_neg.sub_const _).const_cpow (Or.inl hN0)
    exact (((h1.add h2).add h3).differentiableOn).sub (differentiableOn_tsum_emPiece hN K)
  have hgd : DifferentiableOn ℂ g U := by
    have h1 : Differentiable ℂ (fun w : ℂ => (N:ℂ) ^ (1 - w)) :=
      (differentiable_id.const_sub 1).const_cpow (Or.inl hN0)
    exact (differentiable_riemannZeta₁.differentiableOn.sub h1.differentiableOn).sub
      (((differentiable_id.sub_const 1).differentiableOn).mul hHd)
  have hrel : ∀ z : ℂ, z ≠ 1 → g z = (z - 1) *
      (riemannZeta z - (emMain z N K - ∑' i : ℕ, emPiece z K (N+i))) := fun z hz => by
    have h1 : z - 1 ≠ 0 := sub_ne_zero.mpr hz
    have h2 : riemannZeta₁ z = (z - 1) * riemannZeta z := by
      rw [riemannZeta_eq_inv_sub_mul hz, mul_inv_cancel_left₀ h1]
    simp only [hg, hH, emMain, h2]
    field_simp
    ring
  have h2U : (2:ℂ) ∈ U := by
    have : (1:ℝ) ≤ K := by exact_mod_cast hK
    show 1 - (K:ℝ) < (2:ℂ).re
    norm_num
    linarith
  have hzero : g =ᶠ[𝓝 (2:ℂ)] 0 := by
    have h : {z : ℂ | 1 < z.re} ∈ 𝓝 (2:ℂ) :=
      (isOpen_lt continuous_const continuous_re).mem_nhds (by simp)
    filter_upwards [h] with z hz
    have hz1 : z ≠ 1 := fun h => by
      rw [h] at hz
      simp at hz
    rw [hrel z hz1, riemannZeta_eq_emMain_sub_of_one_lt_re hN hK hz, sub_self, mul_zero,
      Pi.zero_apply]
  have hall := (hgd.analyticOnNhd hUo).eqOn_zero_of_preconnected_of_eventuallyEq_zero
    hUc.isPreconnected h2U hzero
  have h0 := hall (x := w) hw
  rw [hrel w hw1, Pi.zero_apply] at h0
  exact sub_eq_zero.mp ((mul_eq_zero.mp h0).resolve_left (sub_ne_zero.mpr hw1))

/-! ### The explicit remainder bound -/

/-- General bound: any `C` with `|B_K| ≤ C` on `[0,1]` gives a remainder bound. -/
theorem norm_riemannZeta_sub_emMain_le_of_bound {N K : ℕ} (hN : 1 ≤ N) (hK : 1 ≤ K) {w : ℂ}
    (hw : 1 - (K:ℝ) < w.re) (hw1 : w ≠ 1) {C : ℝ}
    (hC : ∀ t ∈ Icc (0:ℝ) 1, |bernoulliFun K t| ≤ C) :
    ‖riemannZeta w - emMain w N K‖
      ≤ ‖poch w K‖ / K.factorial * C * ((N:ℝ) ^ (1 - w.re - K) / (w.re + K - 1)) := by
  rw [riemannZeta_eq_emMain_sub hN hK hw hw1, sub_sub_cancel_left, norm_neg]
  exact norm_tsum_emPiece_le hN (by linarith) hC

/-- **R2.** Euler–Maclaurin for `ζ` with explicit remainder, even order `2m`,
valid for `Re w > 1 - 2m`, `w ≠ 1`. -/
theorem norm_riemannZeta_sub_emMain_le {N m : ℕ} (hN : 1 ≤ N) (hm : 1 ≤ m) {w : ℂ}
    (hw : 1 - 2 * (m:ℝ) < w.re) (hw1 : w ≠ 1) :
    ‖riemannZeta w - emMain w N (2*m)‖
      ≤ ‖poch w (2*m)‖ * |(bernoulli (2*m) : ℝ)| / (2*m).factorial
          * ((N:ℝ) ^ (1 - w.re - 2*m) / (w.re + 2*m - 1)) := by
  have h := norm_riemannZeta_sub_emMain_le_of_bound (N := N) (K := 2*m) hN (by omega)
    (w := w) (by push_cast; linarith) hw1
    (fun t ht => abs_bernoulliFun_two_mul_le (by omega) ht)
  push_cast at h
  rwa [div_mul_eq_mul_div] at h

/-- Order 2 written out: finite sum, `N^(1−w)/(w−1)`, `N^(−w)/2`, `w N^(−w−1)/12`. -/
theorem norm_riemannZeta_sub_two_le {N : ℕ} (hN : 1 ≤ N) {w : ℂ} (hw : -1 < w.re)
    (hw1 : w ≠ 1) :
    ‖riemannZeta w - ((∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w)) + (N : ℂ) ^ (1 - w) / (w - 1)
        + (N : ℂ) ^ (-w) / 2 + w * (N : ℂ) ^ (-w - 1) / 12)‖
      ≤ ‖w * (w + 1)‖ / 12 * ((N:ℝ) ^ (-w.re - 1) / (w.re + 1)) := by
  have h := norm_riemannZeta_sub_emMain_le (N := N) (m := 1) hN le_rfl (w := w)
    (by push_cast; linarith) hw1
  have hb : bernoulli 2 = 1/6 := by
    rw [bernoulli_eq_bernoulli'_of_ne_one (by norm_num), bernoulli'_two]
  have hm : emMain w N (2*1) = (∑ n ∈ Finset.Ico 1 N, (n : ℂ) ^ (-w))
      + (N : ℂ) ^ (1 - w) / (w - 1) + (N : ℂ) ^ (-w) / 2 + w * (N : ℂ) ^ (-w - 1) / 12 := by
    have : Finset.Ico 1 2 = {1} := rfl
    simp only [emMain, mul_one, this, Finset.sum_singleton, emTerm, poch, Finset.prod_range_one,
      Nat.cast_zero, add_zero, Nat.reduceAdd, hb, Nat.factorial_two, Nat.cast_one,
      Nat.cast_ofNat, Rat.cast_div, Rat.cast_one, Rat.cast_ofNat]
    ring
  have hp : poch w (2*1) = w * (w + 1) := by
    simp [poch, Finset.prod_range_succ]
  rw [hm, hp] at h
  refine h.trans_eq ?_
  have e1 : (1:ℝ) - w.re - 2 * ((1:ℕ):ℝ) = -w.re - 1 := by push_cast; ring
  have e2 : w.re + 2 * ((1:ℕ):ℝ) - 1 = w.re + 1 := by push_cast; ring
  have e3 : |((bernoulli (2*1) : ℚ) : ℝ)| / ((2*1).factorial : ℝ) = 1/12 := by
    rw [mul_one, hb]
    norm_num [Nat.factorial]
  rw [e1, e2, mul_div_assoc, e3]
  ring

/-! ### Sanity checks (non-vacuity) -/

/-- At `w = 0` the order-2 remainder bound is `0`, so the formula gives `ζ(0) = −1/2`
(a check of the signs of the main term, independent of `riemannZeta_zero`). -/
theorem sanity_zeta_zero : riemannZeta 0 = -1/2 := by
  have h := norm_riemannZeta_sub_two_le (N := 1) le_rfl (w := 0) (by norm_num) zero_ne_one
  norm_num at h
  linear_combination h

/-- At `w = 2`, `N = 1`: `‖ζ(2) − 5/3‖ ≤ 1/6` (true value of the left side: about `0.022`). -/
theorem sanity_zeta_two : ‖riemannZeta 2 - 5/3‖ ≤ 1/6 := by
  have h := norm_riemannZeta_sub_two_le (N := 1) le_rfl (w := 2) (by norm_num) (by norm_num)
  norm_num at h
  exact h

end FrustratedOptimality.EM
