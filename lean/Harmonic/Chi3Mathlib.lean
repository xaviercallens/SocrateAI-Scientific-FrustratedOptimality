/-
Harmonic.Chi3Mathlib — the local character `Harmonic.Triangular.chi3` is a Mathlib Dirichlet character mod 3.
SocrateAI Lab, 19 Dec 2026.  Producer: Claude.  Not independently verified; tier PROPOSED (none set).

Proved: `chi3 n = chi3D (n : ZMod 3)` where `chi3D : DirichletCharacter ℂ 3` is the quadratic character of `ZMod 3`
(valued in ℤ, pushed to ℂ); hence `chi3 = fun n => chi3D n`, `LSeries chi3 s = LSeries (chi3D ·) s`,
`= DirichletCharacter.LFunction chi3D s` for Re s > 1, and the hexagonal factorisation restated with Mathlib's
`LFunction`.  The classical identity `eisenstein` stays an explicit hypothesis (as in Triangular.lean).
Gap: none for the stated goals.
-/
import Mathlib
import Harmonic.Triangular

open Complex LSeries

namespace Harmonic.Chi3Mathlib

noncomputable section

/-- the nontrivial Dirichlet character mod 3 of Mathlib: quadratic character of `ZMod 3`, cast to `ℂ`. -/
def chi3D : DirichletCharacter ℂ 3 :=
  (quadraticChar (ZMod 3)).ringHomComp (Int.castRingHom ℂ)

lemma chi3D_apply (a : ZMod 3) : chi3D a = ((quadraticChar (ZMod 3) a : ℤ) : ℂ) := rfl

lemma chi3D_zero : chi3D 0 = 0 := by
  rw [chi3D_apply]; simp

lemma chi3D_one : chi3D 1 = 1 := by
  rw [chi3D_apply]; simp

lemma chi3D_two : chi3D 2 = -1 := by
  have h : (2 : ZMod 3) = -1 := by decide
  rw [h, chi3D_apply, quadraticChar_neg_one_iff_not_isSquare.mpr (by decide)]
  simp

theorem chi3_eq_chi3D (n : ℕ) : Harmonic.Triangular.chi3 n = chi3D (n : ZMod 3) := by
  have hc : (n : ZMod 3) = ((n % 3 : ℕ) : ZMod 3) := by
    rw [ZMod.natCast_eq_natCast_iff']
    simp
  unfold Harmonic.Triangular.chi3
  have : n % 3 < 3 := Nat.mod_lt _ (by norm_num)
  rcases (by omega : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2) with h | h | h
  · rw [hc, h]; simp [chi3D_zero]
  · rw [hc, h]; simp [chi3D_one]
  · rw [hc, h]; simp [chi3D_two]

theorem chi3_funext : Harmonic.Triangular.chi3 = fun n : ℕ => chi3D (n : ZMod 3) :=
  funext chi3_eq_chi3D

theorem LSeries_chi3_eq (s : ℂ) :
    LSeries Harmonic.Triangular.chi3 s = LSeries (fun n : ℕ => chi3D (n : ZMod 3)) s := by
  rw [chi3_funext]

theorem LSeries_chi3_eq_LFunction {s : ℂ} (hs : 1 < s.re) :
    LSeries Harmonic.Triangular.chi3 s = DirichletCharacter.LFunction chi3D s := by
  rw [LSeries_chi3_eq, DirichletCharacter.LFunction_eq_LSeries chi3D hs]

/-- hexagonal factorisation restated with Mathlib's `DirichletCharacter.LFunction`. -/
theorem triangular_factorisation_LFunction
    (eisenstein : ∀ n : ℕ, 0 < n →
      (Harmonic.Triangular.r n : ℂ) = 6 * ∑ d ∈ n.divisors, Harmonic.Triangular.chi3 d)
    {s : ℂ} (hs : 1 < s.re) :
    LSeries (fun n => (Harmonic.Triangular.r n : ℂ)) s
      = 6 * riemannZeta s * DirichletCharacter.LFunction chi3D s := by
  rw [Harmonic.Triangular.triangular_factorisation eisenstein hs, LSeries_chi3_eq_LFunction hs]

#print axioms chi3_eq_chi3D
#print axioms chi3_funext
#print axioms LSeries_chi3_eq
#print axioms LSeries_chi3_eq_LFunction
#print axioms triangular_factorisation_LFunction

end

end Harmonic.Chi3Mathlib
