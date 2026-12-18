/-
Argument criterion and support-function criterion: the logical core of the hand proofs b.1, c.1, d.1 of
experiments/F18_beyond_lattices/PREREG.md (and of F21c).

What is checked here (abstract, no number theory):
  * exp L = -1  iff  L = (2k+1) pi i;  then pi <= |Im L|;
  * if c != 0 and |Im L| < pi then c * (1 + exp L) != 0                       (argument criterion);
  * if L = sum' g i with |Im (g i)| <= a i and sum' a i < pi, same conclusion  (termwise bounds);
  * if c != 0 and, for one phi in (0, pi), both  Re L cos phi + Im L sin phi < pi sin phi  and
    Re L cos phi - Im L sin phi < pi sin phi,  then c * (1 + exp L) != 0       (support-function criterion).
What is NOT checked here: that the q = 5 function equals c * (1 + exp L) with c = zeta(s)(1 + 3*5^-s)/2 != 0 and
L the stated sum of principal logarithms; the bounds |Im g(p^-s)| <= 2 arctan(p^-sigma) and the 5-part bound; the
monotonicity in sigma; every numerical value (those are Arb computations). No tier is claimed by this file.
-/
import Mathlib

namespace ArgCriterion
open Complex

theorem exp_eq_neg_one_iff (L : ℂ) : exp L = -1 ↔ ∃ k : ℤ, L = (2 * (k : ℂ) + 1) * (Real.pi * I) := by
  constructor
  · intro h
    have h1 : exp (L - Real.pi * I) = 1 := by
      rw [exp_sub, h, exp_pi_mul_I]; norm_num
    obtain ⟨n, hn⟩ := exp_eq_one_iff.mp h1
    refine ⟨n, ?_⟩
    have h2 : L = Real.pi * I + n * (2 * Real.pi * I) := by rw [← hn]; ring
    rw [h2]; ring
  · rintro ⟨k, rfl⟩
    have h2 : (2 * (k : ℂ) + 1) * (Real.pi * I) = Real.pi * I + k * (2 * Real.pi * I) := by ring
    rw [h2, exp_add, exp_pi_mul_I, exp_int_mul_two_pi_mul_I]; norm_num

theorem re_im_of_odd_multiple (k : ℤ) :
    ((2 * (k : ℂ) + 1) * (Real.pi * I)).re = 0 ∧ ((2 * (k : ℂ) + 1) * (Real.pi * I)).im = (2 * (k : ℝ) + 1) * Real.pi := by
  constructor <;> simp

theorem pi_le_abs_im_of_exp_eq_neg_one {L : ℂ} (h : exp L = -1) : Real.pi ≤ |L.im| := by
  obtain ⟨k, rfl⟩ := (exp_eq_neg_one_iff L).mp h
  rw [(re_im_of_odd_multiple k).2, abs_mul, abs_of_pos Real.pi_pos]
  have hz : (1 : ℤ) ≤ |2 * k + 1| := Int.one_le_abs (by omega)
  have hr : (1 : ℝ) ≤ |2 * (k : ℝ) + 1| := by exact_mod_cast hz
  nlinarith [Real.pi_pos]

/-- Argument criterion. -/
theorem ne_zero_of_abs_im_lt_pi {c L : ℂ} (hc : c ≠ 0) (hL : |L.im| < Real.pi) : c * (1 + exp L) ≠ 0 := by
  intro h
  rcases mul_eq_zero.mp h with h0 | h0
  · exact hc h0
  · have h1 : exp L = -1 := by linear_combination h0
    exact absurd (pi_le_abs_im_of_exp_eq_neg_one h1) (not_le.mpr hL)

/-- Argument criterion with termwise bounds on an absolutely bounded sum. -/
theorem ne_zero_of_termwise_bound {ι : Type*} {c : ℂ} (hc : c ≠ 0) (g : ι → ℂ) (a : ι → ℝ)
    (hg : Summable g) (ha : Summable a) (hb : ∀ i, |(g i).im| ≤ a i) (hA : ∑' i, a i < Real.pi) :
    c * (1 + exp (∑' i, g i)) ≠ 0 := by
  apply ne_zero_of_abs_im_lt_pi hc
  have hs : Summable fun i => |(g i).im| := Summable.of_nonneg_of_le (fun i => abs_nonneg _) hb ha
  have h1 : (∑' i, g i).im = ∑' i, (g i).im := Complex.im_tsum hg
  have h2 : |∑' i, (g i).im| ≤ ∑' i, |(g i).im| := by
    have := norm_tsum_le_tsum_norm (f := fun i => (g i).im) (by simpa [Real.norm_eq_abs] using hs)
    simpa [Real.norm_eq_abs] using this
  have h3 : ∑' i, |(g i).im| ≤ ∑' i, a i := hs.tsum_le_tsum hb ha
  rw [h1]; linarith

/-- Support-function criterion (phi = pi/2 gives the argument criterion). -/
theorem ne_zero_of_support {c L : ℂ} (hc : c ≠ 0) (φ : ℝ) (h0 : 0 < φ) (hπ : φ < Real.pi)
    (hplus : L.re * Real.cos φ + L.im * Real.sin φ < Real.pi * Real.sin φ)
    (hminus : L.re * Real.cos φ - L.im * Real.sin φ < Real.pi * Real.sin φ) : c * (1 + exp L) ≠ 0 := by
  intro h
  rcases mul_eq_zero.mp h with hz | hz
  · exact hc hz
  · have h1 : exp L = -1 := by linear_combination hz
    obtain ⟨k, rfl⟩ := (exp_eq_neg_one_iff L).mp h1
    rw [(re_im_of_odd_multiple k).1, (re_im_of_odd_multiple k).2] at hplus hminus
    have hs : 0 < Real.sin φ := Real.sin_pos_of_pos_of_lt_pi h0 hπ
    have hp : 0 < Real.pi * Real.sin φ := mul_pos Real.pi_pos hs
    rcases le_or_gt 0 k with hk | hk
    · have hr : (0 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
      nlinarith [mul_nonneg hr hp.le]
    · have hr : (k : ℝ) ≤ -1 := by exact_mod_cast (by omega : k ≤ -1)
      nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ -1 - (k : ℝ)) hp.le]

/-- Support-function criterion with a negative target w (Niemeier, F21d): if c != 0, w < 0 and, for one phi in
(0, pi), the two support inequalities hold with log(-w) cos phi + pi sin phi on the right, then c * (exp L - w) != 0.
With w = -1 this is `ne_zero_of_support` for c * (1 + exp L). -/
theorem ne_zero_of_support_neg {c L : ℂ} {w : ℝ} (hc : c ≠ 0) (hw : w < 0) (φ : ℝ) (h0 : 0 < φ) (hπ : φ < Real.pi)
    (hplus : L.re * Real.cos φ + L.im * Real.sin φ < Real.log (-w) * Real.cos φ + Real.pi * Real.sin φ)
    (hminus : L.re * Real.cos φ - L.im * Real.sin φ < Real.log (-w) * Real.cos φ + Real.pi * Real.sin φ) :
    c * (exp L - w) ≠ 0 := by
  intro h
  rcases mul_eq_zero.mp h with hz | hz
  · exact hc hz
  · have hexp : exp L = w := by linear_combination hz
    have hpos : 0 < -w := by linarith
    have h1 : exp (L - (Real.log (-w) : ℂ)) = -1 := by
      rw [exp_sub, hexp, ← ofReal_exp, Real.exp_log hpos]
      have : ((-w : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hpos.ne'
      field_simp
      push_cast; ring
    obtain ⟨k, hk⟩ := (exp_eq_neg_one_iff _).mp h1
    have hre : L.re = Real.log (-w) := by
      have := congrArg Complex.re hk
      simp at this; rw [Real.log_neg_eq_log]; linarith
    have him : L.im = (2 * (k : ℝ) + 1) * Real.pi := by
      have := congrArg Complex.im hk
      simpa using this
    rw [hre, him] at hplus hminus
    have hs : 0 < Real.sin φ := Real.sin_pos_of_pos_of_lt_pi h0 hπ
    have hp : 0 < Real.pi * Real.sin φ := mul_pos Real.pi_pos hs
    rcases le_or_gt 0 k with hk0 | hk0
    · have hr : (0 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk0
      nlinarith [mul_nonneg hr hp.le]
    · have hr : (k : ℝ) ≤ -1 := by exact_mod_cast (by omega : k ≤ -1)
      nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ -1 - (k : ℝ)) hp.le]

end ArgCriterion

#print axioms ArgCriterion.exp_eq_neg_one_iff
#print axioms ArgCriterion.pi_le_abs_im_of_exp_eq_neg_one
#print axioms ArgCriterion.ne_zero_of_abs_im_lt_pi
#print axioms ArgCriterion.ne_zero_of_termwise_bound
#print axioms ArgCriterion.ne_zero_of_support
#print axioms ArgCriterion.ne_zero_of_support_neg
