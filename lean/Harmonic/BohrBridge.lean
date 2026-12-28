/-
Harmonic.BohrBridge — STATEMENT ONLY (P4 of the Pince roadmap, 28 Dec 2026). Producer: Claude. Frozen for Xav's review:
no proof will be written before he has read the statement. Nothing is proved here; `Statement` is a `Prop`, not a theorem.

Reading: Z(s) = Σ b(n) n^(-s) converges absolutely for Re s > α. χ is completely multiplicative with |χ(p)| = 1 on primes
(a point of the Bohr torus). If the twisted series Σ b(n) χ(n) n^(-s) vanishes at s₀ with Re s₀ > α, then Z has zeros whose
real part is as close to Re s₀ as one wants, and with imaginary part as large as one wants.
Source of the mathematics: Righetti, arXiv:1601.05212v3, Theorem B (see experiments/PINCE/PB/literature.md); Bohr's
original (Math. Ann. 79, 1918) has not been read. No simplicity or isolation of the zero is assumed: a series that is not
identically zero has isolated zeros, and if b = 0 the conclusion holds trivially.
-/
import Mathlib

namespace Harmonic.BohrBridge

/-- A point of the Bohr torus: completely multiplicative, modulus one on primes. -/
def TorusPoint (χ : ℕ → ℂ) : Prop :=
  χ 1 = 1 ∧ (∀ m n : ℕ, χ (m * n) = χ m * χ n) ∧ ∀ p : ℕ, p.Prime → ‖χ p‖ = 1

/-- P4, the statement under review. -/
def Statement : Prop :=
  ∀ (b : ℕ → ℂ) (α : ℝ), (∀ σ : ℝ, α < σ → LSeriesSummable b σ) →
  ∀ χ : ℕ → ℂ, TorusPoint χ →
  ∀ s₀ : ℂ, α < s₀.re → LSeries (fun n => b n * χ n) s₀ = 0 →
  ∀ ε : ℝ, 0 < ε → ∀ T : ℝ, ∃ ρ : ℂ, |ρ.re - s₀.re| < ε ∧ T < ρ.im ∧ LSeries b ρ = 0

/-- Mutant M1 (no absolute convergence): the hypothesis on `α` is dropped. NOT a valid mutant (V2 agy, N2): Mathlib sets
`LSeries b ρ = 0` when `b` is not summable at `ρ`, so M1 is equivalent to `Statement`. Kept for the record; M1b replaces it. -/
def MutantNoConvergence : Prop :=
  ∀ (b : ℕ → ℂ), ∀ χ : ℕ → ℂ, TorusPoint χ →
  ∀ s₀ : ℂ, LSeries (fun n => b n * χ n) s₀ = 0 →
  ∀ ε : ℝ, 0 < ε → ∀ T : ℝ, ∃ ρ : ℂ, |ρ.re - s₀.re| < ε ∧ T < ρ.im ∧ LSeries b ρ = 0

/-- Mutant M1b (no absolute convergence, junk value excluded): as M1, but the zeros must lie where `b` is summable.
False: for `b n = n ^ n` and `χ = 1` the series is summable nowhere and `LSeries` is `0` everywhere, so the hypothesis holds and the
conclusion fails. -/
def MutantNoConvergenceSummable : Prop :=
  ∀ (b : ℕ → ℂ), ∀ χ : ℕ → ℂ, TorusPoint χ →
  ∀ s₀ : ℂ, LSeries (fun n => b n * χ n) s₀ = 0 →
  ∀ ε : ℝ, 0 < ε → ∀ T : ℝ, ∃ ρ : ℂ, |ρ.re - s₀.re| < ε ∧ T < ρ.im ∧ LSeriesSummable b ρ ∧ LSeries b ρ = 0

/-- Mutant M2 (θ not multiplicative): any unimodular sequence. Expected false: χ can kill a coefficient pattern
that Z does not share. -/
def MutantNotMultiplicative : Prop :=
  ∀ (b : ℕ → ℂ) (α : ℝ), (∀ σ : ℝ, α < σ → LSeriesSummable b σ) →
  ∀ χ : ℕ → ℂ, (∀ n, ‖χ n‖ = 1) →
  ∀ s₀ : ℂ, α < s₀.re → LSeries (fun n => b n * χ n) s₀ = 0 →
  ∀ ε : ℝ, 0 < ε → ∀ T : ℝ, ∃ ρ : ℂ, |ρ.re - s₀.re| < ε ∧ T < ρ.im ∧ LSeries b ρ = 0

end Harmonic.BohrBridge
