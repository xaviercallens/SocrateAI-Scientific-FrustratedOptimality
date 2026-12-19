/-
Harmonic.TwoLayer — "two partials beating": the exact zeros of a two-layer Dirichlet polynomial and of the local factor 1 - p^(1-s),
and the arithmetic of musical intervals in log-pitch.  SocrateAI Lab, 19 Dec 2026.  Producer: Claude.  Not independently verified; no tier set.

Image.  A shell of norm n of a crystal is a partial of "pitch" log n (musical pitch is the logarithm of a frequency: an octave adds log 2).
Z(σ+it) = Σ a(n) n^(-σ) e^(-i t log n) is a sum of oscillations in t.  Two partials beat with period 2π / (log n₂ - log n₁): the zeros of the
two-layer part sit exactly one beat apart.  The theorems below are about the TWO-LAYER TOY only, not about a crystal zeta function:
they say where the toy vanishes (σ₀ and the spacing in t), and that intervals add and never close (octave vs fifth).
-/
import Mathlib

open Complex

namespace Harmonic

private lemma npow_eq (n : ℕ) (hn : 0 < n) (s : ℂ) :
    (n : ℂ) ^ (-s) = Complex.exp (-(s * (Real.log n : ℂ))) := by
  have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  rw [Complex.cpow_def_of_ne_zero hn0, ← Complex.natCast_log]
  congr 1; ring

private lemma key_lemma {a₁ a₂ : ℝ} (ha1 : a₁ ≠ 0) {n₁ n₂ : ℕ} (h₁ : 0 < n₁) (h₂ : 0 < n₂) (s : ℂ) :
    (a₁ : ℂ) * (n₁ : ℂ) ^ (-s) + (a₂ : ℂ) * (n₂ : ℂ) ^ (-s) = 0 ↔
      Complex.exp (s * ((Real.log n₂ - Real.log n₁ : ℝ) : ℂ)) = -(a₂ : ℂ) / (a₁ : ℂ) := by
  rw [npow_eq n₁ h₁, npow_eq n₂ h₂]
  have e1 : Complex.exp (-(s * (Real.log n₁ : ℂ))) =
      Complex.exp (s * ((Real.log n₂ - Real.log n₁ : ℝ) : ℂ)) * Complex.exp (-(s * (Real.log n₂ : ℂ))) := by
    rw [← Complex.exp_add]; congr 1; push_cast; ring
  have ha1c : (a₁ : ℂ) ≠ 0 := by exact_mod_cast ha1
  rw [e1]
  have hne : Complex.exp (-(s * (Real.log n₂ : ℂ))) ≠ 0 := Complex.exp_ne_zero _
  constructor
  · intro h
    rw [eq_div_iff ha1c]
    apply mul_right_cancel₀ hne
    linear_combination h
  · intro h
    rw [eq_div_iff ha1c] at h
    linear_combination Complex.exp (-(s * (Real.log n₂ : ℂ))) * h

/-- Zeros of a₁ n₁^{-s} + a₂ n₂^{-s} for opposite-sign coefficients: exactly the points σ₀ + 2πik/log(n₂/n₁). -/
theorem two_layer_zero_iff {a₁ a₂ : ℝ} (ha : a₁ * a₂ < 0) {n₁ n₂ : ℕ} (h₁ : 0 < n₁) (h₁₂ : n₁ < n₂) (s : ℂ) :
    (a₁ : ℂ) * (n₁ : ℂ) ^ (-s) + (a₂ : ℂ) * (n₂ : ℂ) ^ (-s) = 0 ↔
      ∃ k : ℤ, s = ((Real.log (-a₂ / a₁) / (Real.log n₂ - Real.log n₁) : ℝ) : ℂ)
        + ((2 * Real.pi * k / (Real.log n₂ - Real.log n₁) : ℝ) : ℂ) * Complex.I := by
  have h₂ : 0 < n₂ := h₁.trans h₁₂
  have hD : 0 < Real.log n₂ - Real.log n₁ := by
    have := Real.log_lt_log (by exact_mod_cast h₁) (by exact_mod_cast h₁₂ : (n₁ : ℝ) < n₂)
    linarith
  have ha1 : a₁ ≠ 0 := by rintro rfl; simp at ha
  have hr : 0 < -a₂ / a₁ := by
    have : -a₂ / a₁ = -(a₁ * a₂) / (a₁ * a₁) := by field_simp
    rw [this]; exact div_pos (by linarith) (mul_self_pos.mpr ha1)
  rw [key_lemma ha1 h₁ h₂]
  have hrc : -(a₂ : ℂ) / (a₁ : ℂ) = (((-a₂ / a₁ : ℝ)) : ℂ) := by push_cast; ring
  have hlog : Complex.exp ((Real.log (-a₂ / a₁) : ℝ) : ℂ) = -(a₂ : ℂ) / (a₁ : ℂ) := by
    rw [hrc, ← Complex.ofReal_exp, Real.exp_log hr]
  have hDc : ((Real.log n₂ - Real.log n₁ : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  rw [← hlog, Complex.exp_eq_exp_iff_exists_int]
  generalize Real.log (-a₂ / a₁) = L
  generalize hDg : Real.log n₂ - Real.log n₁ = D at hDc hD ⊢
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have : s = ((L : ℝ) + k * (2 * Real.pi * Complex.I)) / (D : ℂ) := by
      field_simp; linear_combination hk
    rw [this]; push_cast; field_simp
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    rw [hk]; push_cast; field_simp

/-- Same-sign coefficients: the zeros are shifted by half a beat, t = 2π(k + 1/2)/log(n₂/n₁). -/
theorem two_layer_zero_iff_same {a₁ a₂ : ℝ} (ha : 0 < a₁ * a₂) {n₁ n₂ : ℕ} (h₁ : 0 < n₁) (h₁₂ : n₁ < n₂) (s : ℂ) :
    (a₁ : ℂ) * (n₁ : ℂ) ^ (-s) + (a₂ : ℂ) * (n₂ : ℂ) ^ (-s) = 0 ↔
      ∃ k : ℤ, s = ((Real.log (a₂ / a₁) / (Real.log n₂ - Real.log n₁) : ℝ) : ℂ)
        + ((2 * Real.pi * ((k : ℝ) + 1 / 2) / (Real.log n₂ - Real.log n₁) : ℝ) : ℂ) * Complex.I := by
  have h₂ : 0 < n₂ := h₁.trans h₁₂
  have hD : 0 < Real.log n₂ - Real.log n₁ := by
    have := Real.log_lt_log (by exact_mod_cast h₁) (by exact_mod_cast h₁₂ : (n₁ : ℝ) < n₂)
    linarith
  have ha1 : a₁ ≠ 0 := by rintro rfl; simp at ha
  have hr : 0 < a₂ / a₁ := by
    have : a₂ / a₁ = (a₁ * a₂) / (a₁ * a₁) := by field_simp
    rw [this]; exact div_pos ha (mul_self_pos.mpr ha1)
  rw [key_lemma ha1 h₁ h₂]
  have hrc : -(a₂ : ℂ) / (a₁ : ℂ) = Complex.exp (((Real.log (a₂ / a₁) : ℝ) : ℂ) + Real.pi * Complex.I) := by
    rw [Complex.exp_add, Complex.exp_pi_mul_I, ← Complex.ofReal_exp, Real.exp_log hr]; push_cast; ring
  have hDc : ((Real.log n₂ - Real.log n₁ : ℝ) : ℂ) ≠ 0 := by exact_mod_cast hD.ne'
  rw [hrc, Complex.exp_eq_exp_iff_exists_int]
  generalize Real.log (a₂ / a₁) = L
  generalize hDg : Real.log n₂ - Real.log n₁ = D at hDc hD ⊢
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have : s = (((L : ℝ) : ℂ) + Real.pi * Complex.I + k * (2 * Real.pi * Complex.I)) / (D : ℂ) := by
      field_simp; linear_combination hk
    rw [this]; push_cast; field_simp; ring
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    rw [hk]; push_cast; field_simp; ring

/-- The first beat: for a fixed interval n₂/n₁ the spacing between consecutive zeros in t is 2π/log(n₂/n₁). -/
theorem beat_spacing {a₁ a₂ : ℝ} (ha : a₁ * a₂ < 0) {n₁ n₂ : ℕ} (h₁ : 0 < n₁) (h₁₂ : n₁ < n₂) (s : ℂ)
    (hs : (a₁ : ℂ) * (n₁ : ℂ) ^ (-s) + (a₂ : ℂ) * (n₂ : ℂ) ^ (-s) = 0) :
    (a₁ : ℂ) * (n₁ : ℂ) ^ (-(s + (2 * Real.pi / (Real.log n₂ - Real.log n₁) : ℝ) * Complex.I))
      + (a₂ : ℂ) * (n₂ : ℂ) ^ (-(s + (2 * Real.pi / (Real.log n₂ - Real.log n₁) : ℝ) * Complex.I)) = 0 := by
  obtain ⟨k, hk⟩ := (two_layer_zero_iff ha h₁ h₁₂ s).mp hs
  refine (two_layer_zero_iff ha h₁ h₁₂ _).mpr ⟨k + 1, ?_⟩
  have hD : (Real.log n₂ - Real.log n₁) ≠ 0 := by
    have := Real.log_lt_log (by exact_mod_cast h₁) (by exact_mod_cast h₁₂ : (n₁ : ℝ) < n₂)
    linarith
  rw [hk]; push_cast; field_simp; ring

/-- The exact 2D case: the local factor 1 - p^(1-s) vanishes exactly at the "harmonics of p" on the line Re s = 1: s = 1 + 2πik/log p.
(That it is a factor of the checkerboard and triangular sums is a classical identity, NOT proved here.) -/
theorem local_factor_zero_iff {p : ℕ} (hp : 1 < p) (s : ℂ) :
    1 - (p : ℂ) ^ (1 - s) = 0 ↔ ∃ k : ℤ, s = 1 + ((2 * Real.pi * k / Real.log p : ℝ) : ℂ) * Complex.I := by
  have hp0 : (p : ℂ) ≠ 0 := by exact_mod_cast (by omega : p ≠ 0)
  have hlog : 0 < Real.log p := Real.log_pos (by exact_mod_cast hp)
  have hlc : (Real.log p : ℂ) ≠ 0 := by exact_mod_cast hlog.ne'
  rw [sub_eq_zero, eq_comm, Complex.cpow_def_of_ne_zero hp0, ← Complex.natCast_log, Complex.exp_eq_one_iff]
  generalize Real.log (p : ℝ) = L at hlc hlog ⊢
  constructor
  · rintro ⟨n, hn⟩
    refine ⟨-n, ?_⟩
    have : s = 1 - n * (2 * Real.pi * Complex.I) / (L : ℂ) := by
      field_simp; linear_combination -hn
    rw [this]; push_cast; ring
  · rintro ⟨k, hk⟩
    refine ⟨-k, ?_⟩
    rw [hk]; push_cast; field_simp; ring

/-- Intervals add in log-pitch: octave + fifth = twelfth. -/
theorem octave_add_fifth : Real.log 2 + Real.log (3 / 2) = Real.log 3 := by
  rw [← Real.log_mul (by norm_num) (by norm_num)]; norm_num

/-- Twelve fifths overshoot seven octaves (the Pythagorean comma): (3/2)^12 ≠ 2^7. -/
theorem pythagorean_comma : ((3 : ℚ) / 2) ^ 12 ≠ 2 ^ 7 := by norm_num

/-- The octave and the fifth never close: no power of 3 is a power of 2. -/
theorem no_pow_three_eq_pow_two (p q : ℕ) (hq : 0 < q) : 3 ^ q ≠ 2 ^ p := by
  intro h
  rcases Nat.eq_zero_or_pos p with rfl | hp
  · have : 3 ^ q = 1 := by simpa using h
    have h3 : 1 < 3 ^ q := Nat.one_lt_pow hq.ne' (by norm_num)
    omega
  · have h2 : 2 ∣ 3 ^ q := by rw [h]; exact dvd_pow_self 2 hp.ne'
    have := (Nat.Prime.dvd_of_dvd_pow Nat.prime_two h2)
    omega

/-- Consequently the two "octaves" T₂ = 2π/log 2 and T₃ = 2π/log 3 are incommensurable: k₁ T₂ = k₂ T₃ has no solution in positive integers. -/
theorem octave_periods_incommensurable (k₁ k₂ : ℕ) (h₁ : 0 < k₁) (h₂ : 0 < k₂) :
    (k₁ : ℝ) * (2 * Real.pi / Real.log 2) ≠ (k₂ : ℝ) * (2 * Real.pi / Real.log 3) := by
  intro h
  have l2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have l3 : 0 < Real.log 3 := Real.log_pos (by norm_num)
  have hpi : 0 < Real.pi := Real.pi_pos
  have : (k₁ : ℝ) * Real.log 3 = (k₂ : ℝ) * Real.log 2 := by
    field_simp at h; nlinarith [h, hpi]
  have e : Real.log ((3 : ℝ) ^ k₁) = Real.log ((2 : ℝ) ^ k₂) := by
    rw [Real.log_pow, Real.log_pow]; exact this
  have := Real.log_injOn_pos (Set.mem_Ioi.mpr (by positivity)) (Set.mem_Ioi.mpr (by positivity)) e
  exact no_pow_three_eq_pow_two k₂ k₁ h₁ (by exact_mod_cast this)

/-- First shells of the NaCl lattice sum (charge (-1)^(x+y+z)), counted by the kernel: a(1) = -6, a(2) = +12. -/
noncomputable def naclCoef (n : ℕ) : ℤ :=
  ∑ x ∈ Finset.Icc (-(n : ℤ)) n, ∑ y ∈ Finset.Icc (-(n : ℤ)) n, ∑ z ∈ Finset.Icc (-(n : ℤ)) n,
    if x ^ 2 + y ^ 2 + z ^ 2 = (n : ℤ) then (if (x + y + z) % 2 = 0 then 1 else -1) else 0

theorem naclCoef_one : naclCoef 1 = -6 := by decide +kernel
theorem naclCoef_two : naclCoef 2 = 12 := by decide +kernel
theorem naclCoef_three : naclCoef 3 = -8 := by decide +kernel

/-- The NaCl two-layer toy -6·1^(-s) + 12·2^(-s) vanishes exactly at s = 1 + 2πik/log 2: the octave, on the line Re s = 1.
(The real NaCl zeros lie near t = k·2π/log 2 but at Re s ≈ 1.6-1.8: the toy fixes the spacing, not the real part.) -/
theorem nacl_toy_zeros (s : ℂ) :
    ((naclCoef 1 : ℤ) : ℂ) * ((1 : ℕ) : ℂ) ^ (-s) + ((naclCoef 2 : ℤ) : ℂ) * ((2 : ℕ) : ℂ) ^ (-s) = 0 ↔
      ∃ k : ℤ, s = 1 + ((2 * Real.pi * k / Real.log 2 : ℝ) : ℂ) * Complex.I := by
  rw [naclCoef_one, naclCoef_two]
  have h := two_layer_zero_iff (a₁ := -6) (a₂ := 12) (by norm_num) (n₁ := 1) (n₂ := 2) (by norm_num) (by norm_num) s
  have e1 : Real.log (-12 / -6 : ℝ) = Real.log 2 := by norm_num
  have e2 : Real.log ((2 : ℕ) : ℝ) - Real.log ((1 : ℕ) : ℝ) = Real.log 2 := by simp
  rw [e1, e2, div_self (Real.log_pos (by norm_num : (1 : ℝ) < 2)).ne'] at h
  simpa using h

end Harmonic

#print axioms Harmonic.two_layer_zero_iff
#print axioms Harmonic.two_layer_zero_iff_same
#print axioms Harmonic.beat_spacing
#print axioms Harmonic.local_factor_zero_iff
#print axioms Harmonic.octave_add_fifth
#print axioms Harmonic.pythagorean_comma
#print axioms Harmonic.no_pow_three_eq_pow_two
#print axioms Harmonic.octave_periods_incommensurable
#print axioms Harmonic.naclCoef_one
#print axioms Harmonic.naclCoef_two
#print axioms Harmonic.naclCoef_three
#print axioms Harmonic.nacl_toy_zeros
