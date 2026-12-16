/-
  LeechZero1.lean — Leech track, milestone M3 of `lean/ROADMAP_LEECH.md`.

  The Dirichlet series Σ a(n) n^{-s} (`LSeries leechCoeff`, a(n) given by the σ-formula) has a
  zero with 12.384 < Re s < 12.385 and 23.3299 < Im s < 23.3300, and converges there.

  Certificate at c = 12.38401494645 + 23.32995957480 i, radius r = 2·10⁻⁶, step h = 4·10⁻⁶:
  * sup bound ‖Z‖ ≤ 2331 on Re s ≥ 12.125, hence ‖Z″‖ ≤ 233100 near c (Cauchy);
  * Z′(c) from the slope (Z(c+h) − Z(c))/h;
  * Z(c), Z(c+h) from Z = (65520/691)(ζ(s) ζ(s−11) − Σ τ(n) n^{-s}), ζ by Euler–Maclaurin
    (N = 30, order 10), the τ series cut after n = 30, all in ball arithmetic at 100 bits,
    checked by `decide +kernel` (no `native_decide`).

  The statement is about `leechCoeff`. `LeechZeros.lean` (frozen, human gate) is not touched.
  The lattice meaning of a(n) (M5) is NOT proved here.

  STATUS: producer's proofs, proposed tier A (awaiting review).

Attribution: that the Leech zeta function has infinitely many zeros in Re s > 12 is a theorem of Nakamura and
Pankowski (J. Math. Anal. Appl. 433, 2016, Cor. 1.6); Proskurin (Zap. Nauchn. Sem. POMI 404, 2012) computed such
zeros numerically without certificates. What this file adds is only a kernel-checked certificate for one zero of the
sigma-formula series. "First" means first in this repository; no search for earlier formalisations of it was made.
-/
import FrustratedOptimality.LeechZeroExist
import FrustratedOptimality.LeechEM
import FrustratedOptimality.LeechEncl
import FrustratedOptimality.LeechZeta
import FrustratedOptimality.LeechHecke
import Mathlib.Analysis.Complex.Liouville
import Mathlib.Analysis.SumIntegralComparisons
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic

open Complex Finset Metric Set ArithmeticFunction LSeries
open scoped ArithmeticFunction.sigma

namespace FrustratedOptimality.Zero1

open FrustratedOptimality.Leech FrustratedOptimality.Encl FrustratedOptimality.EM

/-! ### 1. Sup bound on a larger half-plane -/

theorem sum_rpow_le (M : ℕ) : ∑ i ∈ range M, ((i + 1 : ℕ) : ℝ) ^ (-(9 / 8) : ℝ) ≤ 9 := by
  cases M with
  | zero => simp
  | succ K =>
    rw [sum_range_succ']
    have hanti : AntitoneOn (fun x : ℝ => x ^ (-(9 / 8) : ℝ)) (Icc (1 : ℝ) (1 + (K : ℝ))) := by
      intro x hx y _ hxy
      exact Real.rpow_le_rpow_of_nonpos (lt_of_lt_of_le one_pos hx.1) hxy (by norm_num)
    have h1 := hanti.sum_le_integral
    have h2 : ∫ x in (1 : ℝ)..1 + (K : ℝ), x ^ (-(9 / 8) : ℝ) ≤ 8 := by
      have hK : (0 : ℝ) ≤ K := Nat.cast_nonneg K
      rw [integral_rpow (Or.inr ⟨by norm_num, by
        rw [Set.uIcc_of_le (by linarith), Set.mem_Icc]
        rintro ⟨h, -⟩
        linarith⟩), Real.one_rpow]
      have h3 : (0 : ℝ) ≤ (1 + (K : ℝ)) ^ (-(9 / 8) + 1 : ℝ) := Real.rpow_nonneg (by linarith) _
      rw [div_le_iff_of_neg (by norm_num)]
      linarith
    have e : ∑ i ∈ range K, ((i + 1 + 1 : ℕ) : ℝ) ^ (-(9 / 8) : ℝ)
        = ∑ i ∈ range K, (1 + ((i + 1 : ℕ) : ℝ)) ^ (-(9 / 8) : ℝ) := by
      refine sum_congr rfl fun i _ => ?_
      congr 1
      push_cast
      ring
    rw [e, zero_add, Nat.cast_one, Real.one_rpow]
    linarith

theorem norm_leech_LSeries_le {w : ℂ} (hw : 97 / 8 ≤ w.re) : ‖LSeries leechCoeff w‖ ≤ 2331 := by
  have hs : LSeriesSummable leechCoeff w := leechCoeff_LSeriesSummable (by linarith)
  have hsn : Summable (fun n => ‖term leechCoeff w n‖) := Summable.norm hs
  refine (norm_tsum_le_tsum_norm hsn).trans ?_
  rw [hsn.tsum_eq_zero_add, term_zero, norm_zero, zero_add]
  refine Real.tsum_le_of_sum_range_le (fun n => norm_nonneg _) fun M => ?_
  have h : ∀ i ∈ range M, ‖term leechCoeff w (i + 1)‖
      ≤ 259 * ((i + 1 : ℕ) : ℝ) ^ (-(9 / 8) : ℝ) := by
    intro i _
    rw [term_of_ne_zero (Nat.succ_ne_zero i), norm_div,
      Complex.norm_natCast_cpow_of_pos (Nat.succ_pos i)]
    have hx : (1 : ℝ) ≤ ((i + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.succ_le_succ (Nat.zero_le i)
    have hx0 : (0 : ℝ) < ((i + 1 : ℕ) : ℝ) := lt_of_lt_of_le one_pos hx
    rw [div_le_iff₀ (Real.rpow_pos_of_pos hx0 _), mul_assoc, ← Real.rpow_add hx0]
    refine (norm_leechCoeff_le (i + 1)).trans (mul_le_mul_of_nonneg_left ?_ (by norm_num))
    rw [← Real.rpow_natCast]
    refine Real.rpow_le_rpow_of_exponent_le hx ?_
    push_cast
    linarith
  refine (sum_le_sum h).trans ?_
  rw [← mul_sum]
  have := sum_rpow_le M
  linarith

/-! ### 2. Analyticity, Cauchy estimates, slope lemma -/

theorem analytic_leech : AnalyticOnNhd ℂ (LSeries leechCoeff) {z : ℂ | 12 < z.re} := by
  refine DifferentiableOn.analyticOnNhd (fun z hz => ?_)
    (isOpen_lt continuous_const Complex.continuous_re)
  have h0 : 0 < (z.re - 12) / 2 := by
    have : 12 < z.re := hz
    linarith
  have h := leech_LSeries_diffContOnCl (c := z) h0 (by
    have : 12 < z.re := hz
    linarith)
  exact (h.differentiableAt isOpen_ball (mem_ball_self h0)).differentiableWithinAt

theorem re_ge_of_dist {u v : ℂ} {R : ℝ} (h : dist v u ≤ R) : u.re - R ≤ v.re := by
  have h1 := (Complex.abs_re_le_norm (v - u)).trans (dist_eq_norm v u ▸ h)
  rw [Complex.sub_re] at h1
  have := (abs_le.mp h1).1
  linarith

theorem diffContOnCl_of_re {f : ℂ → ℂ} (hf : AnalyticOnNhd ℂ f {z : ℂ | 12 < z.re}) {u : ℂ}
    {R : ℝ} (hR : 0 < R) (hu : 12 < u.re - R) : DiffContOnCl ℂ f (ball u R) := by
  refine DifferentiableOn.diffContOnCl fun z hz => ?_
  rw [closure_ball u hR.ne'] at hz
  have hz' : 12 < z.re := lt_of_lt_of_le hu (re_ge_of_dist (mem_closedBall.mp hz))
  exact (hf z hz').differentiableAt.differentiableWithinAt

theorem norm_deriv_leech_le {u : ℂ} (hu : 12.225 ≤ u.re) :
    ‖deriv (LSeries leechCoeff) u‖ ≤ 23310 := by
  have h := norm_deriv_le_of_forall_mem_sphere_norm_le (c := u) (R := 1 / 10) (C := 2331)
    (f := LSeries leechCoeff) (by norm_num)
    (diffContOnCl_of_re analytic_leech (by norm_num) (by norm_num at hu ⊢; linarith))
    (fun v hv => norm_leech_LSeries_le (by
      have := re_ge_of_dist (mem_sphere.mp hv).le
      norm_num at hu ⊢
      linarith))
  refine h.trans_eq (by norm_num)

theorem norm_deriv2_leech_le {z : ℂ} (hz : 12.325 ≤ z.re) :
    ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ 233100 := by
  have h := norm_deriv_le_of_forall_mem_sphere_norm_le (c := z) (R := 1 / 10) (C := 23310)
    (f := deriv (LSeries leechCoeff)) (by norm_num)
    (diffContOnCl_of_re analytic_leech.deriv (by norm_num) (by norm_num at hz ⊢; linarith))
    (fun v hv => norm_deriv_leech_le (by
      have := re_ge_of_dist (mem_sphere.mp hv).le
      norm_num at hz ⊢
      linarith))
  refine h.trans_eq (by norm_num)

/-- Slope lemma: the difference quotient approximates the derivative up to `M h`. -/
theorem norm_slope_sub_le {f : ℂ → ℂ} {c : ℂ} {h M : ℝ} (hh : 0 < h) (hM : 0 ≤ M)
    (hf : AnalyticOnNhd ℂ f (closedBall c h))
    (h2 : ∀ z ∈ closedBall c h, ‖deriv (deriv f) z‖ ≤ M) :
    ‖f (c + h) - f c - deriv f c * h‖ ≤ M * h * h := by
  have hc : c ∈ closedBall c h := mem_closedBall_self hh.le
  have hch : c + (h : ℂ) ∈ closedBall c h := by
    rw [mem_closedBall, dist_eq_norm, add_sub_cancel_left, Complex.norm_real,
      Real.norm_of_nonneg hh.le]
  have h1 : ∀ z ∈ closedBall c h, ‖deriv f z - deriv f c‖ ≤ M * h := by
    intro z hz
    have := (convex_closedBall c h).norm_image_sub_le_of_norm_deriv_le (𝕜 := ℂ)
      (fun w hw => (hf.deriv w hw).differentiableAt) h2 hc hz
    refine this.trans (mul_le_mul_of_nonneg_left ?_ hM)
    rw [← dist_eq_norm]
    exact mem_closedBall.mp hz
  have hg : ∀ z ∈ closedBall c h,
      HasDerivAt (fun z => f z - deriv f c * z) (deriv f z - deriv f c) z := by
    intro z hz
    have a := (hf z hz).differentiableAt.hasDerivAt
    have b := (hasDerivAt_id z).const_mul (deriv f c)
    rw [mul_one] at b
    exact a.sub b
  have := (convex_closedBall c h).norm_image_sub_le_of_norm_deriv_le (𝕜 := ℂ)
    (f := fun z => f z - deriv f c * z) (C := M * h)
    (fun w hw => (hg w hw).differentiableAt)
    (fun w hw => by rw [(hg w hw).deriv]; exact h1 w hw) hc hch
  have e : f (c + h) - deriv f c * (c + h) - (f c - deriv f c * c)
      = f (c + h) - f c - deriv f c * h := by ring
  rw [e, add_sub_cancel_left, Complex.norm_real, Real.norm_of_nonneg hh.le] at this
  exact this

/-! ### 3. Euler–Maclaurin with N = 30, order 10: explicit form and rational error -/

theorem bernoulli_small : bernoulli 2 = 1 / 6 ∧ bernoulli 3 = 0 ∧ bernoulli 4 = -1 / 30 ∧
    bernoulli 5 = 0 ∧ bernoulli 6 = 1 / 42 ∧ bernoulli 7 = 0 ∧ bernoulli 8 = -1 / 30 ∧
    bernoulli 9 = 0 ∧ bernoulli 10 = 5 / 66 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- The corrections of `emMain w 30 10` divided by `30^(-w)`. -/
noncomputable def corr (w : ℂ) : ℂ :=
  poch w 1 / 360 - poch w 3 / 19440000 + poch w 5 / 734832000000
    - poch w 7 / 26453952000000000 + poch w 9 / 942818849280000000000

theorem emTerm_eq (w : ℂ) (j : ℕ) :
    emTerm w 30 j = (30 : ℂ) ^ (-w) *
      (poch w j * (bernoulli (j + 1) : ℂ) / (j + 1).factorial / 30 ^ j) := by
  unfold emTerm
  rw [show ((30 : ℕ) : ℂ) = 30 by norm_num, Complex.cpow_sub _ _ (by norm_num),
    Complex.cpow_natCast]
  ring

theorem emMain_eq (w : ℂ) :
    emMain w 30 10 = (∑ n ∈ Finset.Ico (1 : ℕ) 30, (n : ℂ) ^ (-w)) + 30 * (30 : ℂ) ^ (-w) / (w - 1)
      + (30 : ℂ) ^ (-w) / 2 + (30 : ℂ) ^ (-w) * corr w := by
  obtain ⟨b2, b3, b4, b5, b6, b7, b8, b9, b10⟩ := bernoulli_small
  have h1 : ((30 : ℕ) : ℂ) ^ (1 - w) = 30 * (30 : ℂ) ^ (-w) := by
    rw [show ((30 : ℕ) : ℂ) = 30 by norm_num, sub_eq_add_neg,
      Complex.cpow_add _ _ (by norm_num), Complex.cpow_one]
  have h2 : ∑ j ∈ Finset.Ico 1 10, emTerm w 30 j = (30 : ℂ) ^ (-w) * corr w := by
    simp only [emTerm_eq]
    rw [← mul_sum]
    congr 1
    rw [Finset.sum_Ico_eq_sum_range]
    simp only [show 10 - 1 = 9 by norm_num, sum_range_succ, sum_range_zero, Nat.reduceAdd,
      b2, b3, b4, b5, b6, b7, b8, b9, b10, corr, Nat.factorial]
    push_cast
    ring
  unfold emMain
  rw [h1, h2, show ((30 : ℕ) : ℂ) = 30 by norm_num]

theorem norm_poch_le {w : ℂ} {M : ℝ} (hw : ‖w‖ ≤ M) (k : ℕ) :
    ‖poch w k‖ ≤ ∏ i ∈ range k, (M + i) := by
  unfold poch
  rw [norm_prod]
  refine Finset.prod_le_prod₀ (fun _ _ => norm_nonneg _) fun i _ => ?_
  refine (norm_add_le _ _).trans ?_
  rw [Complex.norm_natCast]
  linarith

/-- Rational form of the remainder bound, for N = 30, order 10. -/
def emNum (M : ℕ) : ℕ := (∏ i ∈ range 10, (M + i)) * 5
def emDen : ℕ := 66 * Nat.factorial 10 * 30 ^ 10 * 10

theorem norm_zeta_sub_emMain30 {w : ℂ} (hw : 1 ≤ w.re) (hw1 : w ≠ 1) {M : ℕ} (hM : ‖w‖ ≤ M) :
    ‖riemannZeta w - emMain w 30 10‖ ≤ (emNum M : ℝ) / emDen := by
  have h := norm_riemannZeta_sub_emMain_le (N := 30) (m := 5) (by norm_num) (by norm_num)
    (w := w) (by push_cast; linarith) hw1
  rw [show (2 * 5 : ℕ) = 10 by norm_num] at h
  refine h.trans ?_
  have hB : |(bernoulli 10 : ℝ)| = 5 / 66 := by
    rw [bernoulli_small.2.2.2.2.2.2.2.2]
    norm_num
  have h1 : ((30 : ℕ) : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ)) ≤ (1 : ℝ) / 30 ^ 10 := by
    refine (Real.rpow_le_rpow_of_exponent_le (y := 1 - w.re - 2 * ((5 : ℕ) : ℝ))
      (z := -((10 : ℕ) : ℝ)) (by norm_num) (by push_cast; linarith)).trans_eq ?_
    rw [Real.rpow_neg (by norm_num), Real.rpow_natCast, one_div]
    norm_num
  have h2 : ((30 : ℕ) : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ)) / (w.re + 2 * ((5 : ℕ) : ℝ) - 1)
      ≤ (1 : ℝ) / 30 ^ 10 / 10 :=
    div_le_div₀ (by positivity) h1 (by norm_num) (by push_cast; linarith)
  have h3 := norm_poch_le hM 10
  rw [hB]
  have h4 : 0 ≤ ((30 : ℕ) : ℝ) ^ (1 - w.re - 2 * ((5 : ℕ) : ℝ))
      / (w.re + 2 * ((5 : ℕ) : ℝ) - 1) :=
    div_nonneg (Real.rpow_nonneg (by positivity) _) (by push_cast; linarith)
  refine (mul_le_mul (div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_right h3 (by norm_num)) (by positivity)) h2 h4
    (by positivity)).trans_eq ?_
  unfold emNum emDen
  push_cast
  ring

/-! ### 4. τ(n) as integers and the tail of L(Δ, s) -/

/-- τ(1), …, τ(30). -/
def tauList : List ℤ :=
  [1, -24, 252, -1472, 4830, -6048, -16744, 84480, -113643, -115920, 534612, -370944, -577738,
   401856, 1217160, 987136, -6905934, 2727432, 10661420, -7109760, -4219488, -12830688, 18643272,
   21288960, -25499225, 13865712, -73279080, 24647168, 128406630, -29211840]

def tauZ (n : ℕ) : ℤ := tauList.getD (n - 1) 0

def tauCheck (n : ℕ) : Bool :=
  decide (762048 * tauZ n
    = 65520 * (sigma 11 n : ℤ) + 696528 * (sigma 5 n : ℤ)
      - 691 * 254016 * (conv5 n : ℤ))

theorem tauCheck_all : (List.range' 1 30).all tauCheck = true := by decide +kernel

theorem tau_eq {n : ℕ} (h1 : 1 ≤ n) (h30 : n ≤ 30) : tau n = (tauZ n : ℂ) := by
  have hc : tauCheck n = true :=
    List.all_eq_true.mp tauCheck_all n (by rw [List.mem_range'_1]; omega)
  have hz := of_decide_eq_true hc
  have hC := congrArg (fun z : ℤ => (z : ℂ)) hz
  push_cast at hC
  have h := tau_formula (n := n) h1
  linear_combination (691 / 762048 : ℂ) * h - (1 / 762048 : ℂ) * hC

theorem tail_step {m : ℝ} (hm : 0 < m) :
    1 / (m + 1) ^ 6 ≤ 1 / (5 * m ^ 5) - 1 / (5 * (m + 1) ^ 5) := by
  have h1 : (0 : ℝ) < m + 1 := by linarith
  have e : 1 / (5 * m ^ 5) - 1 / (5 * (m + 1) ^ 5)
      = ((m + 1) ^ 5 - m ^ 5) / (5 * m ^ 5 * (m + 1) ^ 5) := by
    field_simp
  rw [e, div_le_div_iff₀ (by positivity) (by positivity), one_mul]
  have h2 : 5 * m ^ 4 ≤ (m + 1) ^ 5 - m ^ 5 := by
    have : (m + 1) ^ 5 - m ^ 5 = 5 * m ^ 4 + (10 * m ^ 3 + 10 * m ^ 2 + 5 * m + 1) := by ring
    have : (0 : ℝ) ≤ 10 * m ^ 3 + 10 * m ^ 2 + 5 * m + 1 := by positivity
    linarith
  calc 5 * m ^ 5 * (m + 1) ^ 5 ≤ 5 * m ^ 4 * (m + 1) * (m + 1) ^ 5 := by
        refine mul_le_mul_of_nonneg_right ?_ (by positivity)
        have : 5 * m ^ 4 * (m + 1) = 5 * m ^ 5 + 5 * m ^ 4 := by ring
        have : (0 : ℝ) ≤ 5 * m ^ 4 := by positivity
        linarith
    _ = 5 * m ^ 4 * (m + 1) ^ 6 := by ring
    _ ≤ ((m + 1) ^ 5 - m ^ 5) * (m + 1) ^ 6 := mul_le_mul_of_nonneg_right h2 (by positivity)

theorem norm_tau_tail {s : ℂ} (hs : 12 ≤ s.re) :
    ‖LSeries tau s - ∑ n ∈ range 31, term tau s n‖ ≤ 6 / (25 * 30 ^ 5) := by
  have hsum : LSeriesSummable tau s := tau_LSeriesSummable (by linarith)
  have hsn : Summable (fun n => ‖term tau s n‖) := Summable.norm hsum
  have hsn' : Summable (fun i => ‖term tau s (i + 31)‖) := (summable_nat_add_iff 31).mpr hsn
  have e : LSeries tau s - ∑ n ∈ range 31, term tau s n = ∑' i, term tau s (i + 31) := by
    rw [LSeries, ← Summable.sum_add_tsum_nat_add 31 hsum, add_sub_cancel_left]
  rw [e]
  refine (norm_tsum_le_tsum_norm hsn').trans ?_
  refine Real.tsum_le_of_sum_range_le (fun n => norm_nonneg _) fun M => ?_
  set g : ℕ → ℝ := fun i => 6 / 5 * (1 / (5 * ((i : ℝ) + 30) ^ 5)) with hg
  have h : ∀ i ∈ range M, ‖term tau s (i + 31)‖ ≤ g i - g (i + 1) := by
    intro i _
    have hn : i + 31 ≠ 0 := by omega
    have hx : (1 : ℝ) ≤ ((i + 31 : ℕ) : ℝ) := by exact_mod_cast (by omega : 1 ≤ i + 31)
    have hx0 : (0 : ℝ) < ((i + 31 : ℕ) : ℝ) := lt_of_lt_of_le one_pos hx
    have h1 : ‖term tau s (i + 31)‖ ≤ 6 / 5 * (1 / ((i + 31 : ℕ) : ℝ) ^ 6) := by
      rw [term_of_ne_zero hn, norm_div, Complex.norm_natCast_cpow_of_pos (by omega)]
      have hp : ((i + 31 : ℕ) : ℝ) ^ (12 : ℕ) ≤ ((i + 31 : ℕ) : ℝ) ^ s.re := by
        rw [← Real.rpow_natCast]
        exact Real.rpow_le_rpow_of_exponent_le hx (by exact_mod_cast hs)
      refine (div_le_div₀ (by positivity) (norm_tau_le (n := i + 31) (by omega)) (by positivity)
        hp).trans_eq ?_
      have : ((i + 31 : ℕ) : ℝ) ≠ 0 := hx0.ne'
      field_simp
    have h2 := tail_step (m := (i : ℝ) + 30) (by positivity)
    have e1 : (i : ℝ) + 30 + 1 = ((i + 31 : ℕ) : ℝ) := by push_cast; ring
    have e2 : ((i + 1 : ℕ) : ℝ) + 30 = ((i + 31 : ℕ) : ℝ) := by push_cast; ring
    rw [e1] at h2
    refine h1.trans ?_
    simp only [hg]
    rw [e2, ← mul_sub]
    exact mul_le_mul_of_nonneg_left h2 (by norm_num)
  refine (sum_le_sum h).trans ?_
  rw [sum_range_sub']
  have h0 : (0 : ℝ) ≤ g M := by simp only [hg]; positivity
  have h00 : g 0 = 6 / (25 * 30 ^ 5) := by
    simp only [hg, Nat.cast_zero, zero_add]
    norm_num
  linarith

theorem sum_term_tau (s : ℂ) :
    ∑ n ∈ range 31, term tau s n = ∑ n ∈ Finset.Ico 1 31, (tauZ n : ℂ) * (n : ℂ) ^ (-s) := by
  rw [range_eq_Ico, sum_eq_sum_Ico_succ_bot (by norm_num : 0 < 31), term_zero, zero_add]
  refine sum_congr rfl fun n hn => ?_
  rw [Finset.mem_Ico] at hn
  rw [term_of_ne_zero (by omega), tau_eq hn.1 (by omega), Complex.cpow_neg, div_eq_mul_inv]

/-! ### 5. Ball computation -/

/-- Enlarge a ball by num/den. -/
def widen (p : ℕ) (B : Ball) (num den : ℕ) : Ball := ⟨B.x, B.y, B.r + num * 2 ^ p / den + 1⟩

theorem mem_widen {p : ℕ} {B : Ball} {z w : ℂ} (h : Mem p B w) {num den : ℕ} (hd : 0 < den)
    (hz : ‖z - w‖ ≤ (num : ℝ) / den) : Mem p (widen p B num den) z := by
  unfold Mem widen at *
  dsimp only
  have e : z * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)
      = (z - w) * (2 ^ p : ℂ) + (w * (2 ^ p : ℂ) - ((B.x : ℂ) + (B.y : ℂ) * I)) := by ring
  rw [e]
  refine (norm_add_le _ _).trans ?_
  rw [norm_mul, norm_pow, Complex.norm_ofNat]
  have h1 := mul_le_mul_of_nonneg_right hz (show (0 : ℝ) ≤ 2 ^ p by positivity)
  have h2 := natCast_div_add_one (num * 2 ^ p) hd
  have h3 : (num : ℝ) / den * 2 ^ p = ((num * 2 ^ p : ℕ) : ℝ) / den := by
    push_cast; ring
  rw [Nat.cast_add, Nat.cast_add, Nat.cast_one]
  linarith

def neg (p : ℕ) (B : Ball) : Ball := mul p (ofInt p (-1)) B

theorem mem_neg {p : ℕ} {B : Ball} {z : ℂ} (h : Mem p B z) : Mem p (neg p B) (-z) := by
  unfold neg
  have := (mem_ofInt p (-1)).mul h
  rwa [Int.cast_neg, Int.cast_one, neg_one_mul] at this

/-- Ball for Σ_{1 ≤ n ≤ k} g n. -/
def sumB (g : ℕ → Ball) : ℕ → Ball
  | 0 => ⟨0, 0, 0⟩
  | k + 1 => force (add (sumB g k) (g (k + 1))) fun B => B

theorem mem_sumB {p : ℕ} {g : ℕ → Ball} {z : ℕ → ℂ} :
    ∀ k : ℕ, (∀ n, 1 ≤ n → n ≤ k → Mem p (g n) (z n)) →
      Mem p (sumB g k) (∑ n ∈ Finset.Ico 1 (k + 1), z n) := by
  intro k
  induction k with
  | zero => intro _; simpa [sumB] using mem_zero p
  | succ k ih =>
    intro h
    rw [sum_Ico_succ_top (by omega : 1 ≤ k + 1)]
    simp only [sumB, force_eq]
    exact (ih fun n h1 h2 => h n h1 (by omega)).add (h (k + 1) (by omega) le_rfl)

/-- How the ball for n^(-t) is obtained. -/
inductive Step
  | one
  | prime (L : ℤ)
  | comp (i j : ℕ)

/-- Balls for 1^(-t), 2^(-t), …, then the continuation `k`; `false` if a certificate fails. -/
def powsGo (p Ne : ℕ) (a b : ℤ) (d : ℕ) : List Step → List Ball → (List Ball → Bool) → Bool
  | [], acc, k => k acc
  | .one :: rest, acc, k =>
      decide (acc.length = 0) &&
        force (ofInt p 1) fun B => powsGo p Ne a b d rest (acc ++ [B]) k
  | .prime L :: rest, acc, k =>
      force (expBall p Ne ⟨L, 0, 0⟩) fun X =>
        logOK p (acc.length + 1) L X &&
          force (cpowOfLog p Ne (logBallOf p (acc.length + 1) L X) a b d) fun B =>
            powsGo p Ne a b d rest (acc ++ [B]) k
  | .comp i j :: rest, acc, k =>
      decide ((i + 1) * (j + 1) = acc.length + 1 ∧ i < acc.length ∧ j < acc.length) &&
        force (mul p (acc.getD i ⟨0, 0, 0⟩) (acc.getD j ⟨0, 0, 0⟩)) fun B =>
          powsGo p Ne a b d rest (acc ++ [B]) k

/-- Every entry of `l` encloses the corresponding power. -/
def Good (p : ℕ) (t : ℂ) (l : List Ball) : Prop :=
  ∀ i, i < l.length → Mem p (l.getD i ⟨0, 0, 0⟩) (((i + 1 : ℕ) : ℂ) ^ (-t))

theorem Good.snoc {p : ℕ} {t : ℂ} {l : List Ball} (h : Good p t l) {B : Ball}
    (hB : Mem p B (((l.length + 1 : ℕ) : ℂ) ^ (-t))) : Good p t (l ++ [B]) := by
  intro i hi
  rw [List.length_append, List.length_singleton] at hi
  rcases Nat.lt_succ_iff_lt_or_eq.mp hi with hlt | rfl
  · rw [List.getD_append _ _ _ _ hlt]
    exact h i hlt
  · rw [List.getD_append_right _ _ _ _ le_rfl, Nat.sub_self]
    exact hB

theorem powsGo_spec {p Ne : ℕ} (hNe : 0 < Ne) (a b : ℤ) {d : ℕ} (hd : 0 < d) {t : ℂ}
    (ht : t = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) :
    ∀ (steps : List Step) (acc : List Ball) (k : List Ball → Bool), Good p t acc →
      powsGo p Ne a b d steps acc k = true →
      ∃ l : List Ball, Good p t l ∧ l.length = acc.length + steps.length ∧ k l = true := by
  intro steps
  induction steps with
  | nil => intro acc k hg h; exact ⟨acc, hg, rfl, h⟩
  | cons st rest ih =>
    intro acc k hg h
    have fin : ∀ B : Ball, Mem p B (((acc.length + 1 : ℕ) : ℂ) ^ (-t)) →
        powsGo p Ne a b d rest (acc ++ [B]) k = true →
        ∃ l : List Ball, Good p t l ∧ l.length = acc.length + (st :: rest).length
          ∧ k l = true := by
      intro B hB h'
      obtain ⟨l, h1, h2, h3⟩ := ih (acc ++ [B]) k (hg.snoc hB) h'
      refine ⟨l, h1, ?_, h3⟩
      rw [h2, List.length_append, List.length_singleton, List.length_cons]
      omega
    cases st with
    | one =>
      simp only [powsGo, force_eq, Bool.and_eq_true, decide_eq_true_eq] at h
      refine fin _ ?_ h.2
      rw [h.1]
      simpa using mem_ofInt p 1
    | prime L =>
      simp only [powsGo, force_eq, Bool.and_eq_true] at h
      refine fin _ ?_ h.2
      have hm := mem_cpowOfLog hNe (Nat.succ_pos acc.length) (mem_logBall hNe h.1) a b hd
      rw [← ht] at hm
      exact hm
    | comp i j =>
      simp only [powsGo, force_eq, Bool.and_eq_true, decide_eq_true_eq] at h
      obtain ⟨⟨hij, hi, hj⟩, h'⟩ := h
      refine fin _ ?_ h'
      have := Mem.cpow_mul (hg i hi) (hg j hj)
      rwa [hij] at this

/-- Balls for the rising factorials and the corrections. -/
def corrBall (p : ℕ) (W : Ball) : Ball :=
  let f (B : Ball) (i : ℤ) : Ball := mul p B (add W (ofInt p i))
  force W fun p1 =>
  force (f (f p1 1) 2) fun p3 =>
  force (f (f p3 3) 4) fun p5 =>
  force (f (f p5 5) 6) fun p7 =>
  force (f (f p7 7) 8) fun p9 =>
    add (add (add (add (divNat p1 360) (neg p (divNat p3 19440000)))
      (divNat p5 734832000000)) (neg p (divNat p7 26453952000000000)))
      (divNat p9 942818849280000000000)

theorem poch_add_two (w : ℂ) (k : ℕ) :
    poch w (k + 2) = poch w k * (w + (k : ℂ)) * (w + ((k + 1 : ℕ) : ℂ)) := by
  rw [poch_succ, poch_succ]

theorem mem_corrBall {p : ℕ} {W : Ball} {w : ℂ} (h : Mem p W w) :
    Mem p (corrBall p W) (corr w) := by
  have h1 : Mem p W (poch w 1) := by simpa [poch] using h
  have step : ∀ (B : Ball) (k : ℕ) (C : Ball), Mem p B (poch w k) →
      Mem p (mul p (mul p B (add W (ofInt p k))) (add W (ofInt p (k + 1 : ℕ))))
        (poch w (k + 2)) := by
    intro B k _ hB
    rw [poch_add_two]
    have a := h.add (mem_ofInt p (k : ℤ))
    have b := h.add (mem_ofInt p ((k + 1 : ℕ) : ℤ))
    rw [Int.cast_natCast] at a b
    exact (hB.mul a).mul b
  have h3 := step _ 1 W h1
  have h5 := step _ 3 W h3
  have h7 := step _ 5 W h5
  have h9 := step _ 7 W h7
  unfold corrBall corr
  simp only [force_eq]
  have d1 := h1.divNat (m := 360) (by norm_num)
  have d3 := mem_neg (h3.divNat (m := 19440000) (by norm_num))
  have d5 := h5.divNat (m := 734832000000) (by norm_num)
  have d7 := mem_neg (h7.divNat (m := 26453952000000000) (by norm_num))
  have d9 := h9.divNat (m := 942818849280000000000) (by norm_num)
  have := (((d1.add d3).add d5).add d7).add d9
  simp only [Nat.cast_ofNat, ← sub_eq_add_neg] at this
  exact this

/-- Ball for 1/(w − 1), w = (a + b i)/d. -/
def invBall (p : ℕ) (a b : ℤ) (d : ℕ) : Ball :=
  ofFrac p (d * (a - d)) (-(d * b)) ((a - d) * (a - d) + b * b).toNat

theorem mem_invBall (p : ℕ) (a b : ℤ) {d : ℕ} (hd : 0 < d)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b) :
    Mem p (invBall p a b d) (((a : ℂ) + (b : ℂ) * I) / (d : ℂ) - 1)⁻¹ := by
  set Q : ℤ := (a - (d : ℤ)) * (a - d) + b * b with hQ
  have hn : 0 < Q.toNat := by omega
  have h := mem_ofFrac p ((d : ℤ) * (a - d)) (-((d : ℤ) * b)) hn
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hQC : ((Q.toNat : ℕ) : ℂ) = ((a : ℂ) - d) * ((a : ℂ) - d) + (b : ℂ) * b := by
    have e : ((Q.toNat : ℕ) : ℤ) = Q := Int.toNat_of_nonneg hq.le
    have := congrArg (fun z : ℤ => (z : ℂ)) e
    simp only [Int.cast_natCast] at this
    rw [this, hQ]
    push_cast
    ring
  have hQ0 : ((a : ℂ) - d) * ((a : ℂ) - d) + (b : ℂ) * b ≠ 0 := by
    rw [← hQC]
    exact_mod_cast hn.ne'
  have e : (((a : ℂ) + (b : ℂ) * I) / (d : ℂ) - 1)⁻¹
      = ((((d : ℤ) * (a - d) : ℤ) : ℂ) + ((-((d : ℤ) * b) : ℤ) : ℂ) * I)
        / ((Q.toNat : ℕ) : ℂ) := by
    refine inv_eq_of_mul_eq_one_right ?_
    rw [hQC]
    push_cast
    rw [div_sub_one hdC, div_mul_div_comm, div_eq_one_iff_eq (mul_ne_zero hdC hQ0)]
    linear_combination (-((b : ℂ) * b * d)) * I_sq
  rw [e]
  exact h

/-- Ball for `emMain w 30 10`, `g n` enclosing n^(-w), w = (a + b i)/d. -/
def emBall (p : ℕ) (a b : ℤ) (d : ℕ) (g : ℕ → Ball) : Ball :=
  add (add (add (sumB g 29) (mul p (mul p (ofInt p 30) (g 30)) (invBall p a b d)))
    (divNat (g 30) 2)) (mul p (g 30) (corrBall p (ofFrac p a b d)))

theorem mem_emBall {p : ℕ} (a b : ℤ) {d : ℕ} (hd : 0 < d)
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ)) {g : ℕ → Ball}
    (hg : ∀ n, 1 ≤ n → n ≤ 30 → Mem p (g n) ((n : ℂ) ^ (-w))) :
    Mem p (emBall p a b d g) (emMain w 30 10) := by
  rw [emMain_eq]
  have h30 := hg 30 (by norm_num) le_rfl
  rw [Nat.cast_ofNat] at h30
  have hS := mem_sumB (p := p) (g := g) (z := fun n => (n : ℂ) ^ (-w)) 29
    (fun n h1 h2 => hg n h1 (by omega))
  have hI := mem_invBall p a b hd hq
  rw [← hw] at hI
  have hF := mem_ofFrac p a b hd
  rw [← hw] at hF
  have h2 := h30.divNat (m := 2) (by norm_num)
  have h3 := mem_ofInt p 30
  have := ((hS.add ((h3.mul h30).mul hI)).add h2).add (h30.mul (mem_corrBall hF))
  simp only [Int.cast_ofNat, Nat.cast_ofNat, ← div_eq_mul_inv] at this
  exact this

/-- Ball for the Leech series at s = (a + 11 d + b i)/d, `g n` enclosing n^(-(s−11)). -/
def zBall (p : ℕ) (a b : ℤ) (d : ℕ) (g : ℕ → Ball) : Ball :=
  let gs : ℕ → Ball := fun n => divNat (g n) (n ^ 11)
  force (widen p (emBall p (a + 11 * d) b d gs) (emNum 27) emDen) fun A =>
  force (widen p (emBall p a b d g) (emNum 24) emDen) fun B =>
  force (widen p (sumB (fun n => mul p (ofInt p (tauZ n)) (gs n)) 30) 6 (25 * 30 ^ 5)) fun T =>
    mul p (ofFrac p 65520 0 691) (add (mul p A B) (neg p T))

theorem norm_le_of_sq {w : ℂ} {M : ℕ} (h : w.re ^ 2 + w.im ^ 2 ≤ (M : ℝ) ^ 2) : ‖w‖ ≤ M := by
  refine le_of_sq_le_sq ?_ (Nat.cast_nonneg _)
  rw [Complex.sq_norm, Complex.normSq_apply]
  nlinarith

theorem mem_zBall {p : ℕ} (a b : ℤ) {d : ℕ} (hd : 0 < d) {w : ℂ}
    (hw : w = ((a : ℂ) + (b : ℂ) * I) / (d : ℂ))
    (hq : 0 < (a - (d : ℤ)) * (a - d) + b * b)
    (hq' : 0 < (a + 11 * d - (d : ℤ)) * (a + 11 * d - d) + b * b)
    (hre : 1 < w.re) (hre' : w.re ≤ 2) (him : 0 ≤ w.im) (him' : w.im ≤ 23.34)
    {g : ℕ → Ball} (hg : ∀ n, 1 ≤ n → n ≤ 30 → Mem p (g n) ((n : ℂ) ^ (-w))) :
    Mem p (zBall p a b d g) (LSeries leechCoeff (w + 11)) := by
  set s : ℂ := w + 11 with hs
  have hsre : s.re = w.re + 11 := by simp [hs]
  have hsim : s.im = w.im := by simp [hs]
  have hdC : (d : ℂ) ≠ 0 := by exact_mod_cast hd.ne'
  have hs' : s = (((a + 11 * d : ℤ) : ℂ) + (b : ℂ) * I) / (d : ℂ) := by
    rw [hs, hw, div_add' _ _ _ hdC]
    push_cast
    ring
  have hgs : ∀ n, 1 ≤ n → n ≤ 30 → Mem p (divNat (g n) (n ^ 11)) ((n : ℂ) ^ (-s)) := by
    intro n h1 h2
    have h := (hg n h1 h2).divNat (m := n ^ 11) (pow_pos (by omega) _)
    have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast (by omega : n ≠ 0)
    have e : (n : ℂ) ^ (-s) = (n : ℂ) ^ (-w) / ((n ^ 11 : ℕ) : ℂ) := by
      rw [hs, neg_add, ← sub_eq_add_neg, Complex.cpow_sub _ _ hn0,
        show (11 : ℂ) = ((11 : ℕ) : ℂ) by norm_num, Complex.cpow_natCast, Nat.cast_pow]
    rw [e]
    exact h
  have hA := mem_emBall (p := p) (a + 11 * d) b hd hq' hs' hgs
  have hB := mem_emBall (p := p) a b hd hq hw hg
  have hw1 : w ≠ 1 := by
    intro h
    have him0 : w.im = 0 := by rw [h]; simp
    have hre1 : w.re = 1 := by rw [h]; simp
    have hdR : (d : ℝ) ≠ 0 := by exact_mod_cast hd.ne'
    have h' : (a : ℂ) + (b : ℂ) * I = (d : ℂ) := by
      rw [h] at hw
      rw [eq_comm, div_eq_one_iff_eq hdC] at hw
      exact hw
    have ha : (a : ℤ) = d := by
      have := congrArg Complex.re h'
      simp at this
      exact_mod_cast this
    have hb : b = 0 := by
      have := congrArg Complex.im h'
      simpa using this
    rw [ha, hb] at hq
    simp at hq
  have hs1 : s ≠ 1 := by
    intro h
    have := congrArg Complex.re h
    rw [hsre, Complex.one_re] at this
    linarith
  have hMs : ‖s‖ ≤ (27 : ℕ) := norm_le_of_sq (by
    rw [hsre, hsim]
    push_cast
    nlinarith)
  have hMw : ‖w‖ ≤ (24 : ℕ) := norm_le_of_sq (by
    push_cast
    nlinarith)
  have eA := norm_zeta_sub_emMain30 (w := s) (by rw [hsre]; linarith) hs1 hMs
  have eB := norm_zeta_sub_emMain30 hre.le hw1 hMw
  have hden : 0 < emDen := by unfold emDen; positivity
  have hZA := mem_widen (z := riemannZeta s) hA (num := emNum 27) hden eA
  have hZB := mem_widen (z := riemannZeta w) hB (num := emNum 24) hden eB
  have hT := mem_sumB (p := p) (g := fun n => mul p (ofInt p (tauZ n)) (divNat (g n) (n ^ 11)))
    (z := fun n => (tauZ n : ℂ) * (n : ℂ) ^ (-s)) 30
    (fun n h1 h2 => (mem_ofInt p (tauZ n)).mul (hgs n h1 h2))
  have eT := norm_tau_tail (s := s) (by rw [hsre]; linarith)
  rw [sum_term_tau] at eT
  have hZT := mem_widen (z := LSeries tau s) hT (num := 6) (den := 25 * 30 ^ 5) (by norm_num)
    (by exact_mod_cast eT)
  have hK := mem_ofFrac p 65520 0 (d := 691) (by norm_num)
  have hfin := hK.mul ((hZA.mul hZB).add (mem_neg hZT))
  have e : LSeries leechCoeff s
      = (((65520 : ℤ) : ℂ) + ((0 : ℤ) : ℂ) * I) / ((691 : ℕ) : ℂ)
        * (riemannZeta s * riemannZeta w + -LSeries tau s) := by
    rw [leech_LSeries_eq_zeta_sub_tau (s := s) (by rw [hsre]; linarith),
      show s - 11 = w by rw [hs]; ring, ← sub_eq_add_neg]
    norm_num
  unfold zBall
  simp only [force_eq]
  rw [e]
  exact hfin

/-! ### 6. The certificate -/

/-- Recipe for n = 1, …, 30; the integers are candidates for 2^100 log p (checked by `logOK`). -/
def steps : List Step :=
  [.one,
   .prime 878668439483319573618263538048,   -- 2
   .prime 1392656527148238076282643469648,  -- 3
   .comp 1 1,
   .prime 2040204935727155851823815479648,  -- 5
   .comp 1 2,
   .prime 2466734168440171253090038148338,  -- 7
   .comp 1 3, .comp 2 2, .comp 1 4,
   .prime 3039693381847288302164995184976,  -- 11
   .comp 1 5,
   .prime 3251459592541128377103044964680,  -- 13
   .comp 1 6, .comp 2 4, .comp 1 7,
   .prime 3591524596167491333684393963896,  -- 17
   .comp 1 8,
   .prime 3732519839275733294953440093925,  -- 19
   .comp 1 9, .comp 2 6, .comp 1 10,
   .prime 3974711124834728131338879231158,  -- 23
   .comp 1 11, .comp 4 4, .comp 1 12, .comp 2 8, .comp 1 13,
   .prime 4268554580028367704383448539316,  -- 29
   .comp 1 14]

/-- |Z| ≤ 1/500000. -/
def valOK (B : Ball) : Bool :=
  decide (500000 * (B.x.natAbs + B.y.natAbs + B.r) ≤ 2 ^ 100)

/-- The slope ball has radius ≤ 7/10 and centre of modulus ≥ 19. -/
def slopeOK (D : Ball) : Bool :=
  decide (10 * D.r ≤ 7 * 2 ^ 100 ∧ (19 * 2 ^ 100) ^ 2 ≤ D.x.natAbs ^ 2 + D.y.natAbs ^ 2)

def slopeBall (B0 B1 : Ball) : Ball := mul 100 (add B1 (neg 100 B0)) (ofInt 100 250000)

def certificate : Bool :=
  powsGo 100 30 138401494645 2332995957480 (10 ^ 11) steps [] fun l0 =>
  powsGo 100 30 138401894645 2332995957480 (10 ^ 11) steps [] fun l1 =>
  force (zBall 100 138401494645 2332995957480 (10 ^ 11) fun n => l0.getD (n - 1) ⟨0, 0, 0⟩)
    fun B0 =>
  force (zBall 100 138401894645 2332995957480 (10 ^ 11) fun n => l1.getD (n - 1) ⟨0, 0, 0⟩)
    fun B1 =>
  valOK B0 && slopeOK (slopeBall B0 B1)

theorem certificate_ok : certificate = true := by decide +kernel

/-! ### 7. The theorem -/

/-- The centre of the certificate. -/
noncomputable def c0 : ℂ := (1238401494645 + 2332995957480 * I) / 10 ^ 11

theorem c0_re : c0.re = 12.38401494645 := by
  have e : c0 = ((12.38401494645 : ℝ) : ℂ) + ((23.32995957480 : ℝ) : ℂ) * I := by
    unfold c0; push_cast; norm_num; ring
  rw [e, Complex.add_re, Complex.ofReal_re, Complex.re_ofReal_mul, Complex.I_re, mul_zero,
    add_zero]

theorem c0_im : c0.im = 23.32995957480 := by
  have e : c0 = ((12.38401494645 : ℝ) : ℂ) + ((23.32995957480 : ℝ) : ℂ) * I := by
    unfold c0; push_cast; norm_num; ring
  rw [e, Complex.add_im, Complex.ofReal_im, Complex.im_ofReal_mul, Complex.I_im, mul_one,
    zero_add]

/-- The two values delivered by the certificate. -/
theorem certificate_values : ∃ B0 B1 : Ball, Mem 100 B0 (LSeries leechCoeff c0) ∧
    Mem 100 B1 (LSeries leechCoeff (c0 + ((1 / 250000 : ℝ) : ℂ))) ∧
    valOK B0 = true ∧ slopeOK (slopeBall B0 B1) = true := by
  have h := certificate_ok
  unfold certificate at h
  have hg0 : ∀ t : ℂ, Good 100 t [] := fun t i hi => by simp at hi
  set w0 : ℂ := (((138401494645 : ℤ) : ℂ) + ((2332995957480 : ℤ) : ℂ) * I)
    / ((10 ^ 11 : ℕ) : ℂ) with hw0
  set w1 : ℂ := (((138401894645 : ℤ) : ℂ) + ((2332995957480 : ℤ) : ℂ) * I)
    / ((10 ^ 11 : ℕ) : ℂ) with hw1
  have e0 : w0 = ((1.38401494645 : ℝ) : ℂ) + ((23.32995957480 : ℝ) : ℂ) * I := by
    rw [hw0]; push_cast; norm_num; ring
  have e1 : w1 = ((1.38401894645 : ℝ) : ℂ) + ((23.32995957480 : ℝ) : ℂ) * I := by
    rw [hw1]; push_cast; norm_num; ring
  have re0 : w0.re = 1.38401494645 := by
    rw [e0, Complex.add_re, Complex.ofReal_re, Complex.re_ofReal_mul, Complex.I_re, mul_zero,
      add_zero]
  have im0 : w0.im = 23.32995957480 := by
    rw [e0, Complex.add_im, Complex.ofReal_im, Complex.im_ofReal_mul, Complex.I_im, mul_one,
      zero_add]
  have re1 : w1.re = 1.38401894645 := by
    rw [e1, Complex.add_re, Complex.ofReal_re, Complex.re_ofReal_mul, Complex.I_re, mul_zero,
      add_zero]
  have im1 : w1.im = 23.32995957480 := by
    rw [e1, Complex.add_im, Complex.ofReal_im, Complex.im_ofReal_mul, Complex.I_im, mul_one,
      zero_add]
  obtain ⟨l0, g0, len0, k0⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) _ _
    (by positivity) hw0 steps [] _ (hg0 w0) h
  obtain ⟨l1, g1, len1, k1⟩ := powsGo_spec (p := 100) (Ne := 30) (by norm_num) _ _
    (by positivity) hw1 steps [] _ (hg0 w1) k0
  simp only [force_eq, Bool.and_eq_true] at k1
  have hlen : steps.length = 30 := rfl
  rw [List.length_nil, Nat.zero_add, hlen] at len0 len1
  have get : ∀ (l : List Ball) (t : ℂ), Good 100 t l → l.length = 30 →
      ∀ n, 1 ≤ n → n ≤ 30 → Mem 100 (l.getD (n - 1) ⟨0, 0, 0⟩) ((n : ℂ) ^ (-t)) := by
    intro l t hg hl n h1 h2
    have := hg (n - 1) (by omega)
    rwa [Nat.sub_add_cancel h1] at this
  have z0 := mem_zBall (p := 100) 138401494645 2332995957480 (d := 10 ^ 11) (by positivity) hw0
    (by norm_num) (by norm_num) (by rw [re0]; norm_num) (by rw [re0]; norm_num)
    (by rw [im0]; norm_num) (by rw [im0]; norm_num) (get l0 w0 g0 len0)
  have z1 := mem_zBall (p := 100) 138401894645 2332995957480 (d := 10 ^ 11) (by positivity) hw1
    (by norm_num) (by norm_num) (by rw [re1]; norm_num) (by rw [re1]; norm_num)
    (by rw [im1]; norm_num) (by rw [im1]; norm_num) (get l1 w1 g1 len1)
  have s0 : w0 + 11 = c0 := by
    rw [hw0]; unfold c0; push_cast; ring
  have s1 : w1 + 11 = c0 + ((1 / 250000 : ℝ) : ℂ) := by
    rw [hw1]; unfold c0; push_cast; ring
  rw [s0] at z0
  rw [s1] at z1
  exact ⟨_, _, z0, z1, k1.1, k1.2⟩

theorem norm_value_le {B : Ball} {z : ℂ} (h : Mem 100 B z) (hv : valOK B = true) :
    ‖z‖ ≤ 1 / 500000 := by
  have h1 := h.norm_scaled_le
  have h2 := of_decide_eq_true hv
  have h3 : (500000 : ℝ) * ((B.x.natAbs + B.y.natAbs + B.r : ℕ) : ℝ) ≤ 2 ^ 100 := by
    exact_mod_cast h2
  have h4 : ‖z‖ * 2 ^ 100 ≤ 1 / 500000 * 2 ^ 100 := by linarith
  exact le_of_mul_le_mul_right h4 (by positivity)

set_option maxRecDepth 20000 in
theorem slope_data {D : Ball} {z : ℂ} (h : Mem 100 D z) (hv : slopeOK D = true) :
    ∃ a : ℂ, ‖z - a‖ ≤ 7 / 10 ∧ 19 ≤ ‖a‖ := by
  obtain ⟨hr, hm⟩ := of_decide_eq_true hv
  set v : ℂ := (D.x : ℂ) + (D.y : ℂ) * I with hv'
  have hS : (0 : ℝ) < 2 ^ 100 := by positivity
  have hSC : (2 ^ 100 : ℂ) ≠ 0 := pow_ne_zero _ two_ne_zero
  have hnS : ‖(2 ^ 100 : ℂ)‖ = 2 ^ 100 := by rw [norm_pow, Complex.norm_ofNat]
  refine ⟨v / 2 ^ 100, ?_, ?_⟩
  · have h1 : ‖(z - v / 2 ^ 100) * 2 ^ 100‖ ≤ (D.r : ℝ) := by
      rw [sub_mul, div_mul_cancel₀ _ hSC]
      exact h
    rw [norm_mul, hnS] at h1
    have h2 : (10 : ℝ) * D.r ≤ 7 * 2 ^ 100 := by exact_mod_cast hr
    have h3 : ‖z - v / 2 ^ 100‖ * 2 ^ 100 ≤ 7 / 10 * 2 ^ 100 := by linarith
    exact le_of_mul_le_mul_right h3 hS
  · rw [norm_div, hnS, le_div_iff₀ hS]
    refine le_of_sq_le_sq ?_ (norm_nonneg _)
    have e : ‖v‖ ^ 2 = ((D.x.natAbs ^ 2 + D.y.natAbs ^ 2 : ℕ) : ℝ) := by
      rw [Complex.sq_norm, Complex.normSq_apply, Nat.cast_add, Nat.cast_pow, Nat.cast_pow,
        Nat.cast_natAbs, Nat.cast_natAbs, Int.cast_abs, Int.cast_abs, sq_abs, sq_abs, hv']
      simp [sq]
    rw [e]
    exact_mod_cast hm

/-- A zero of the Leech series within 2·10⁻⁶ of c = 12.38401494645 + 23.32995957480 i. -/
theorem leech_LSeries_zero_near :
    ∃ s : ℂ, ‖s - c0‖ < 1 / 500000 ∧ LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s := by
  obtain ⟨B0, B1, z0, z1, hv, hsl⟩ := certificate_values
  set h : ℝ := 1 / 250000 with hh
  have hh0 : 0 < h := by rw [hh]; norm_num
  have hD : Mem 100 (slopeBall B0 B1)
      ((LSeries leechCoeff (c0 + h) + -LSeries leechCoeff c0) * ((250000 : ℤ) : ℂ)) :=
    (z1.add (mem_neg z0)).mul (mem_ofInt 100 250000)
  obtain ⟨a, ha, ha19⟩ := slope_data hD hsl
  have hre : c0.re = 12.38401494645 := c0_re
  have han : AnalyticOnNhd ℂ (LSeries leechCoeff) (closedBall c0 h) := fun z hz => by
    refine analytic_leech z ?_
    have := re_ge_of_dist (mem_closedBall.mp hz)
    rw [hre, hh] at this
    show 12 < z.re
    norm_num at this ⊢
    linarith
  have h2 : ∀ z ∈ closedBall c0 h, ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ 233100 :=
    fun z hz => by
      refine norm_deriv2_leech_le ?_
      have := re_ge_of_dist (mem_closedBall.mp hz)
      rw [hre, hh] at this
      norm_num at this ⊢
      linarith
  have hs := norm_slope_sub_le hh0 (by norm_num : (0 : ℝ) ≤ 233100) han h2
  have hhC : (h : ℂ) ≠ 0 := by exact_mod_cast hh0.ne'
  have hinv : ((250000 : ℤ) : ℂ) = (h : ℂ)⁻¹ := by rw [hh]; push_cast; norm_num
  have hslope : ‖deriv (LSeries leechCoeff) c0 -
      (LSeries leechCoeff (c0 + h) + -LSeries leechCoeff c0) * ((250000 : ℤ) : ℂ)‖
      ≤ 233100 * h := by
    have e : deriv (LSeries leechCoeff) c0 -
        (LSeries leechCoeff (c0 + h) + -LSeries leechCoeff c0) * ((250000 : ℤ) : ℂ)
        = -((LSeries leechCoeff (c0 + h) - LSeries leechCoeff c0
            - deriv (LSeries leechCoeff) c0 * h) / h) := by
      rw [hinv]
      field_simp
      ring
    rw [e, norm_neg, norm_div, Complex.norm_real, Real.norm_of_nonneg hh0.le,
      div_le_iff₀ hh0]
    exact hs
  have hη : ‖deriv (LSeries leechCoeff) c0 - a‖ ≤ 17 / 10 := by
    have := norm_sub_le_norm_sub_add_norm_sub (deriv (LSeries leechCoeff) c0)
      ((LSeries leechCoeff (c0 + h) + -LSeries leechCoeff c0) * ((250000 : ℤ) : ℂ)) a
    have hq : (233100 : ℝ) * h ≤ 1 := by rw [hh]; norm_num
    exact this.trans ((add_le_add (hslope.trans hq) ha).trans (by norm_num))
  set r : ℝ := 1 / 500000 with hr
  have hr0 : 0 < r := by rw [hr]; norm_num
  have h12 : 12 < c0.re - r := by rw [hre, hr]; norm_num
  have hM : ∀ z ∈ ball c0 r, ‖deriv (deriv (LSeries leechCoeff)) z‖ ≤ 233100 := fun z hz => by
    refine norm_deriv2_leech_le ?_
    have := re_ge_of_dist (mem_ball.mp hz).le
    rw [hre, hr] at this
    norm_num at this ⊢
    linarith
  obtain ⟨z, hz, h0⟩ := ZeroExist.exists_zero_of_second_deriv_bound (a := a) (ε := 1 / 500000)
    (η := 17 / 10) (M := 233100) (leech_LSeries_diffContOnCl hr0 h12) hr0
    (norm_value_le z0 hv) hη hM (by
      have h1 : (233100 : ℝ) * r + 17 / 10 ≤ 3 := by rw [hr]; norm_num
      have h3 : 16 * r ≤ (‖a‖ - (233100 * r + 17 / 10)) * r :=
        mul_le_mul_of_nonneg_right (by linarith) hr0.le
      refine lt_of_lt_of_le ?_ h3
      rw [hr]
      norm_num)
  rw [mem_ball, dist_eq_norm] at hz
  refine ⟨z, hz, h0, leechCoeff_LSeriesSummable ?_⟩
  have := re_ge_of_dist (u := c0) (v := z) (R := r) (by rw [dist_eq_norm]; exact hz.le)
  rw [hre, hr] at this
  norm_num at this ⊢
  linarith

/-- **M3.** The Leech Dirichlet series Σ a(n) n^{-s} has a zero in its half-plane of absolute
convergence, with 12.384 < Re s < 12.385 and 23.3299 < Im s < 23.3300; the series converges
there. -/
theorem leech_LSeries_has_zero_beyond_abscissa :
    ∃ s : ℂ, 12.384 < s.re ∧ s.re < 12.385 ∧ 23.3299 < s.im ∧ s.im < 23.3300 ∧
      LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s := by
  obtain ⟨s, hs, h0, hsum⟩ := leech_LSeries_zero_near
  have h1 := (Complex.abs_re_le_norm (s - c0)).trans hs.le
  have h2 := (Complex.abs_im_le_norm (s - c0)).trans hs.le
  rw [Complex.sub_re, c0_re, abs_le] at h1
  rw [Complex.sub_im, c0_im, abs_le] at h2
  refine ⟨s, ?_, ?_, ?_, ?_, h0, hsum⟩
  · norm_num at h1 ⊢; linarith
  · norm_num at h1 ⊢; linarith
  · norm_num at h2 ⊢; linarith
  · norm_num at h2 ⊢; linarith

/-- The same with the bounds of the milestone text: 12.36 < Re s < 12.41. -/
theorem leech_LSeries_exists_zero_re_gt_twelve :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s := by
  obtain ⟨s, h1, h2, -, -, h0, hsum⟩ := leech_LSeries_has_zero_beyond_abscissa
  refine ⟨s, ?_, ?_, h0, hsum⟩
  · norm_num at h1 ⊢; linarith
  · norm_num at h2 ⊢; linarith

end FrustratedOptimality.Zero1
