/-
Harmonic.BohrPoint — the extremal Bohr-torus point of the Leech zeta function is not on the vertical flow.
SocrateAI Lab, 28 Dec 2026 (lot PA of `prereg/PINCE`).  Producer: Claude (written with AI assistance).
PROPOSED, not independently verified; no tier set.  Nothing here is claimed to be new mathematics.

* `no_real_time`  : no real `t` satisfies `2^(-it) = -1` and `3^(-it) = 1`.
* `not_attained`  : CONDITIONAL.  If every zero of `Z` on the line `Re s = σ` gives a zero of `F` at the torus point
                    `(p^(-it))_p`, and if `(z_2, z_p) = (-1, 1)` is the ONLY zero of `F` on the torus, then `Z` has
                    no zero on the line `Re s = σ`.

EXPLICIT HYPOTHESES of `not_attained` (nothing hidden): `hlift` (Bohr lift) and `huniq` (uniqueness on the torus).
Neither is proved here for the Leech lattice; see `experiments/PINCE/PA.md`.
-/
import Mathlib

open Complex

namespace Harmonic.BohrPoint

theorem no_real_time : ¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = -1 ∧ (3 : ℂ) ^ (-(I * t)) = 1 := by
  rintro ⟨t, h2, h3⟩
  rw [cpow_def_of_ne_zero (by norm_num), ← exp_pi_mul_I, exp_eq_exp_iff_exists_int] at h2
  rw [cpow_def_of_ne_zero (by norm_num), exp_eq_one_iff] at h3
  obtain ⟨m, hm⟩ := h2
  obtain ⟨n, hn⟩ := h3
  have l2 : Complex.log 2 = (Real.log 2 : ℝ) := by
    rw [Complex.ofReal_log (by norm_num)]; norm_num
  have l3 : Complex.log 3 = (Real.log 3 : ℝ) := by
    rw [Complex.ofReal_log (by norm_num)]; norm_num
  rw [l2] at hm; rw [l3] at hn
  have e2 : -(Real.log 2 * t) = (2 * m + 1) * Real.pi := by
    generalize Real.log 2 = a at hm
    have h : ((-(a * t) : ℝ) : ℂ) = (((2 * m + 1) * Real.pi : ℝ) : ℂ) := by
      push_cast; apply mul_right_cancel₀ I_ne_zero; linear_combination hm
    exact_mod_cast h
  have e3 : -(Real.log 3 * t) = 2 * n * Real.pi := by
    generalize Real.log 3 = a at hn
    have h : ((-(a * t) : ℝ) : ℂ) = ((2 * n * Real.pi : ℝ) : ℂ) := by
      push_cast; apply mul_right_cancel₀ I_ne_zero; linear_combination hn
    exact_mod_cast h
  have hodd : ((2 * m + 1 : ℤ) : ℝ) ≠ 0 := by exact_mod_cast (by omega : (2 * m + 1 : ℤ) ≠ 0)
  have ht : t ≠ 0 := by
    rintro rfl; apply mul_ne_zero hodd Real.pi_ne_zero; push_cast; linarith
  have key : ((2 * n : ℤ) : ℝ) * Real.log 2 = ((2 * m + 1 : ℤ) : ℝ) * Real.log 3 := by
    apply mul_right_cancel₀ ht; push_cast
    linear_combination (-(2 * n : ℝ)) * e2 + (2 * m + 1 : ℝ) * e3
  have key' := congrArg abs key
  rw [abs_mul, abs_mul, abs_of_pos (Real.log_pos (by norm_num : (1:ℝ) < 2)),
    abs_of_pos (Real.log_pos (by norm_num : (1:ℝ) < 3)), ← Int.cast_abs, ← Int.cast_abs,
    Int.abs_eq_natAbs, Int.abs_eq_natAbs, Int.cast_natCast, Int.cast_natCast,
    ← Real.log_pow, ← Real.log_pow] at key'
  have hp := Real.log_injOn_pos (Set.mem_Ioi.mpr (by positivity)) (Set.mem_Ioi.mpr (by positivity)) key'
  have hN : 2 ^ (2 * n).natAbs = 3 ^ (2 * m + 1).natAbs := by exact_mod_cast hp
  have h0 : (2 * n).natAbs = 0 := by
    by_contra h
    have : Even (3 ^ (2 * m + 1).natAbs) := hN ▸ (even_two.pow_of_ne_zero h)
    exact (Nat.not_even_iff_odd.mpr (Odd.pow (by decide))) this
  rw [h0, pow_zero] at hN
  have : (2 * m + 1).natAbs = 0 := by
    by_contra h
    exact absurd hN.symm (Nat.one_lt_pow h (by norm_num)).ne'
  omega

theorem not_attained (σ : ℝ) (Z : ℂ → ℂ) (F : (Nat.Primes → ℂ) → ℂ)
    (hlift : ∀ t : ℝ, Z (σ + t * I) = 0 → F (fun p => ((p : ℕ) : ℂ) ^ (-(I * t))) = 0)
    (huniq : ∀ z : Nat.Primes → ℂ, (∀ p, ‖z p‖ = 1) → F z = 0 →
      z = fun p : Nat.Primes => if (p : ℕ) = 2 then (-1 : ℂ) else 1) :
    ∀ ρ : ℂ, ρ.re = σ → Z ρ ≠ 0 := by
  intro ρ hρ h0
  have hρ' : ρ = σ + (ρ.im : ℝ) * I := by rw [← hρ]; exact (re_add_im ρ).symm
  have hz := huniq _ (fun p => by
    rw [Complex.norm_natCast_cpow_of_pos p.2.pos]; simp) (hlift ρ.im (by rw [← hρ']; exact h0))
  refine no_real_time ⟨ρ.im, ?_, ?_⟩
  · simpa using congrFun hz ⟨2, Nat.prime_two⟩
  · simpa using congrFun hz ⟨3, Nat.prime_three⟩

end Harmonic.BohrPoint

#print axioms Harmonic.BohrPoint.no_real_time
#print axioms Harmonic.BohrPoint.not_attained
