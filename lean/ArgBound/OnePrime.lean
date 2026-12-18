/-
ArgBound.OnePrime — brick T1 of the Lean tool "zero-free half-planes for combinations of Euler products"
(design note of 18 Dec 2026). Statement: for 0 ≤ x < 1 and |z| = 1, |Im Log(1 - x z)| ≤ arcsin x.
This is the per-prime argument bound used by hand in F18b (experiments/F18_beyond_lattices) and F21c.
Proof: w = 1 - x z has Re w ≥ 1 - x > 0, so Im Log w = arg w ∈ [-π/2, π/2] and sin(arg w) = Im w / |w|;
|Im w| ≤ x |w| because, with Re² z + Im² z = 1, x² Im² z ≤ x² |w|² reduces to 0 ≤ (Re z - x)².
-/
import Mathlib

namespace ArgBound
open Complex

/-- The key inequality |Im (1 - x z)| ≤ x ‖1 - x z‖ for |z| = 1 and x ≥ 0. -/
theorem abs_im_le_mul_norm (x : ℝ) (hx0 : 0 ≤ x) (z : ℂ) (hz : ‖z‖ = 1) :
    |(1 - (x : ℂ) * z).im| ≤ x * ‖1 - (x : ℂ) * z‖ := by
  have hzz : z.re ^ 2 + z.im ^ 2 = 1 := by
    have h := Complex.sq_norm z
    rw [hz, Complex.normSq_apply] at h
    nlinarith [h]
  have him : (1 - (x : ℂ) * z).im = -(x * z.im) := by simp
  have hre : (1 - (x : ℂ) * z).re = 1 - x * z.re := by simp
  have hn2 : ‖1 - (x : ℂ) * z‖ ^ 2 = (1 - x * z.re) ^ 2 + (x * z.im) ^ 2 := by
    rw [Complex.sq_norm, Complex.normSq_apply, hre, him]; ring
  rw [him, abs_neg]
  have hrhs : 0 ≤ x * ‖1 - (x : ℂ) * z‖ := mul_nonneg hx0 (norm_nonneg _)
  rw [← abs_of_nonneg hrhs]
  apply sq_le_sq.mp
  rw [mul_pow, mul_pow, hn2]
  have hxz : (x * z.im) ^ 2 = x ^ 2 * z.im ^ 2 := by ring
  rw [hxz]
  apply mul_le_mul_of_nonneg_left _ (sq_nonneg x)
  nlinarith [sq_nonneg (z.re - x), hzz]

/-- Brick T1: the argument of one Euler factor. -/
theorem abs_im_log_one_sub_le_arcsin (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x < 1) (z : ℂ) (hz : ‖z‖ = 1) :
    |(Complex.log (1 - (x : ℂ) * z)).im| ≤ Real.arcsin x := by
  set w : ℂ := 1 - (x : ℂ) * z with hwdef
  have hzre : z.re ≤ 1 := by
    have := Complex.re_le_norm z; rw [hz] at this; exact this
  have hre : 0 < w.re := by
    have : w.re = 1 - x * z.re := by simp [hwdef]
    rw [this]; nlinarith
  have hw0 : w ≠ 0 := fun h => by rw [h] at hre; simp at hre
  have hnorm : 0 < ‖w‖ := norm_pos_iff.mpr hw0
  rw [Complex.log_im]
  have harg : |arg w| ≤ Real.pi / 2 := Complex.abs_arg_le_pi_div_two_iff.mpr hre.le
  have hb := abs_le.mp harg
  have hsin : |Real.sin (arg w)| ≤ x := by
    rw [Complex.sin_arg, abs_div, abs_of_pos hnorm, div_le_iff₀ hnorm]
    exact abs_im_le_mul_norm x hx0 z hz
  have hs := abs_le.mp hsin
  have hasin : arg w = Real.arcsin (Real.sin (arg w)) :=
    (Real.arcsin_sin (by linarith [hb.1]) hb.2).symm
  rcases le_or_gt 0 (arg w) with h | h
  · rw [abs_of_nonneg h, hasin]
    exact Real.arcsin_le_arcsin hs.2
  · rw [abs_of_neg h, hasin, ← Real.arcsin_neg]
    exact Real.arcsin_le_arcsin (by linarith [hs.1])

end ArgBound

#print axioms ArgBound.abs_im_le_mul_norm
#print axioms ArgBound.abs_im_log_one_sub_le_arcsin
