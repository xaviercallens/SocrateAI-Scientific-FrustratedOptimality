/-
  LeechZeros.lean — énoncé figé du résultat F1 (Tier B : certificat Arb, pas encore Lean)

  Z(s) = Σ_{x ∈ Λ₂₄ \ 0} (|x|²/2)^{-s} = Σ_{n ≥ 2} a(n) n^{-s},
  a(n) = (65520/691) (σ₁₁(n) − τ(n)).

  STATUT : NON COMPILÉ. La preuve Lean d'un zéro certifié par arithmétique
  d'intervalles est un chantier long (interval arithmetic en Lean / import d'un
  certificat Arb vérifié). Tant qu'elle n'est pas close, F1 reste Tier B
  (calcul rigoureux reproductible : experiments/F1_leech_zeros/certify_Z.py).
-/
import Mathlib

namespace FrustratedOptimality.Leech

/-- Coefficients de la série thêta de Leech, indexés par n = |x|²/2.
`ArithmeticFunction.sigma 11` et la fonction τ de Ramanujan (à définir via Δ
si Mathlib ne l'a pas) — définition provisoire, à remplacer. -/
noncomputable def a (n : ℕ) : ℂ := sorry

/-- F1.0 (contrôle, décidable) : a(1) = 0, a(2) = 196560, a(3) = 16773120. -/
theorem a_small : a 1 = 0 ∧ a 2 = 196560 ∧ a 3 = 16773120 := by
  sorry

/-- F1.1 (énoncé principal). La zêta d'Epstein du réseau de Leech a un zéro dans
son demi-plan de convergence absolue Re s > 12. Certificat Arb : un unique zéro dans
le carré de centre 12.38401494645… + 23.32995957480… i et de demi-côté 0.01. -/
theorem leech_zeta_has_zero_beyond_abscissa :
    ∃ s : ℂ, 12.37 < s.re ∧ s.re < 12.40 ∧ 23.31 < s.im ∧ s.im < 23.35 ∧
      LSeries a s = 0 := by
  sorry

/-- F1.2 (corollaire, Bohr). Une infinité de zéros avec Re s > 12.37 :
presque-périodicité uniforme de t ↦ Z(σ + it) dans le demi-plan de convergence
absolue, plus Rouché. Énoncé : pour tout T, un zéro de hauteur > T. -/
theorem leech_zeta_infinitely_many_zeros_beyond_abscissa :
    ∀ T : ℝ, ∃ s : ℂ, 12.36 < s.re ∧ T < s.im ∧ LSeries a s = 0 := by
  sorry

end FrustratedOptimality.Leech
