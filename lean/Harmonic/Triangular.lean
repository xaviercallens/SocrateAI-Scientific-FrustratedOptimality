/-
Harmonic.Triangular — Eisenstein-type factorisation for the hexagonal (A2) lattice.  SocrateAI Lab, 19 Dec 2026.
Producer: Claude.  Not independently verified; no tier set (proposed only).

r(n) = #{(x,y) ∈ ℤ² : x²+xy+y² = n}.  Then, for Re s > 1,  Σ r(n) n^(-s) = 6 ζ(s) L(s, χ₃).
HYPOTHESIS (explicit): the classical identity r(n) = 6 Σ_{d|n} χ₃(d) (n ≥ 1), named `eisenstein`.  It is NOT in Mathlib
(checked by grep: no χ₃ and no hexagonal theta identity), so it is an explicit hypothesis.  χ₃ is defined here by n mod 3.
Proved here: χ₃ is a bounded sequence (summability), the Dirichlet convolution, the final identity.
-/
import Mathlib

open Complex LSeries

namespace Harmonic.Triangular

noncomputable section

/-- solutions of `x²+xy+y² = n`; the box `[-n,n]²` contains all of them (as `x²+xy+y² ≥ (x²+y²)/2`). -/
def sols (n : ℕ) : Finset (ℤ × ℤ) :=
  (Finset.Icc (-(n:ℤ)) n ×ˢ Finset.Icc (-(n:ℤ)) n).filter (fun p => p.1 ^ 2 + p.1 * p.2 + p.2 ^ 2 = (n:ℤ))

def r (n : ℕ) : ℕ := (sols n).card

/-- the nontrivial character mod 3, as `ℕ → ℂ`. -/
def chi3 (n : ℕ) : ℂ := if n % 3 = 1 then 1 else if n % 3 = 2 then -1 else 0

lemma chi3_bound (n : ℕ) : ‖chi3 n‖ ≤ 1 := by
  unfold chi3; split_ifs <;> simp

/-- `g n = Σ_{d | n} χ₃(d)`. -/
def g (n : ℕ) : ℂ := ∑ d ∈ n.divisors, chi3 d

lemma g_eq_conv (n : ℕ) (hn : n ≠ 0) : g n = (LSeries.convolution (1 : ℕ → ℂ) chi3) n := by
  rw [LSeries.convolution_def]
  simp only [Pi.one_apply, one_mul]
  rw [Nat.sum_divisorsAntidiagonal (fun _ b => chi3 b)]
  unfold g
  exact (Nat.sum_div_divisors n (fun d => chi3 d)).symm

lemma summable_chi3 {s : ℂ} (hs : 1 < s.re) : LSeriesSummable chi3 s :=
  LSeriesSummable_of_bounded_of_one_lt_re (m := 1) (fun n _ => chi3_bound n) hs

lemma L_g {s : ℂ} (hs : 1 < s.re) :
    LSeries g s = riemannZeta s * LSeries chi3 s := by
  have h1 : LSeriesSummable (1 : ℕ → ℂ) s := LSeriesSummable_one_iff.mpr hs
  rw [← LSeries_one_eq_riemannZeta hs, ← LSeries_convolution' h1 (summable_chi3 hs)]
  exact LSeries_congr (fun {n} hn => g_eq_conv n hn) s

/-- **Hexagonal factorisation** (Re s > 1), conditional on the classical identity `eisenstein`:
`Σ r(n) n^-s = 6 ζ(s) L(s, χ₃)`. -/
theorem triangular_factorisation
    (eisenstein : ∀ n : ℕ, 0 < n → (r n : ℂ) = 6 * ∑ d ∈ n.divisors, chi3 d)
    {s : ℂ} (hs : 1 < s.re) :
    LSeries (fun n => (r n : ℂ)) s = 6 * riemannZeta s * LSeries chi3 s := by
  have hc : LSeries (fun n => (r n : ℂ)) s = LSeries ((6 : ℂ) • g) s :=
    LSeries_congr (fun {n} hn => by
      rw [eisenstein n (Nat.pos_of_ne_zero hn), Pi.smul_apply, smul_eq_mul]; rfl) s
  rw [hc, LSeries_smul, L_g hs]
  ring

end

#print axioms L_g
#print axioms triangular_factorisation

end Harmonic.Triangular
