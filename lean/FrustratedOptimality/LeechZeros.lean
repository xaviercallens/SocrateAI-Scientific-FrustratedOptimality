/-
  LeechZeros.lean — énoncés figés du résultat F1 (Leech), maintenant prouvés en Lean.

  Z(s) = Σ_{x ∈ Λ₂₄ \ 0} (|x|²/2)^{-s} = Σ_{n ≥ 2} a(n) n^{-s},
  a(n) = (65520/691) (σ₁₁(n) − τ(n)).

  Décision de Xav (17 déc. 2026, consignée dans LL.md) : la fonction `a`, jusqu'ici définie par
  `sorry`, est remplacée par `leechCoeff` (LeechCoeff.lean, formule en σ₁₁ et σ₅). Les trois énoncés
  ci-dessous sont inchangés ; seules les preuves sont ajoutées, comme corollaires de :
  - M1 `leechCoeff_small` (LeechCoeff.lean) pour F1.0 ;
  - M3 `Zero1.leech_LSeries_has_zero_beyond_abscissa` (LeechZero1.lean) pour F1.1 ;
  - M4 `M4.leech_LSeries_zeros_near_M3_unbounded` (LeechM4.lean) pour F1.2.
  Liens : 691·a(n) = 65520·(σ₁₁(n) − τ(n)) est M1b (`leechCoeff_eq_sigma_sub_tau`, LeechTau.lean) ;
  a(m) = nombre de vecteurs de Leech de norme 2m est M5 (lean-m5/LeechM5/Bridge.lean).
-/
import FrustratedOptimality.LeechZero1
import FrustratedOptimality.LeechM4

namespace FrustratedOptimality.Leech

/-- Coefficients de la série thêta de Leech, indexés par n = |x|²/2 : `a n = leechCoeff n`,
c'est-à-dire a(n) = (65520/691)(σ₁₁(n) − τ(n)) pour n ≥ 1 (M1b) et a(0) = 0. -/
noncomputable def a (n : ℕ) : ℂ := leechCoeff n

theorem a_eq_leechCoeff : a = leechCoeff := funext fun _ => rfl

/-- F1.0 (contrôle, décidable) : a(1) = 0, a(2) = 196560, a(3) = 16773120. -/
theorem a_small : a 1 = 0 ∧ a 2 = 196560 ∧ a 3 = 16773120 := by
  rw [a_eq_leechCoeff]
  exact leechCoeff_small

/-- F1.1 (énoncé principal). La zêta d'Epstein du réseau de Leech a un zéro dans
son demi-plan de convergence absolue Re s > 12. Certificat Arb : un unique zéro dans
le carré de centre 12.38401494645… + 23.32995957480… i et de demi-côté 0.01. -/
theorem leech_zeta_has_zero_beyond_abscissa :
    ∃ s : ℂ, 12.37 < s.re ∧ s.re < 12.40 ∧ 23.31 < s.im ∧ s.im < 23.35 ∧
      LSeries a s = 0 := by
  obtain ⟨s, h1, h2, h3, h4, h0, -⟩ := FrustratedOptimality.Zero1.leech_LSeries_has_zero_beyond_abscissa
  refine ⟨s, ?_, ?_, ?_, ?_, ?_⟩
  · norm_num at h1 ⊢; linarith
  · norm_num at h2 ⊢; linarith
  · norm_num at h3 ⊢; linarith
  · norm_num at h4 ⊢; linarith
  · rw [a_eq_leechCoeff]; exact h0

/-- F1.2 (corollaire, Bohr). Une infinité de zéros avec Re s > 12.36 (la preuve via M4 donne Re s > 12.383) :
presque-périodicité uniforme de t ↦ Z(σ + it) dans le demi-plan de convergence
absolue, plus Rouché. Énoncé : pour tout T, un zéro de hauteur > T. -/
theorem leech_zeta_infinitely_many_zeros_beyond_abscissa :
    ∀ T : ℝ, ∃ s : ℂ, 12.36 < s.re ∧ T < s.im ∧ LSeries a s = 0 := by
  intro T
  obtain ⟨s, hT, h1, -, h0, -⟩ :=
    FrustratedOptimality.M4.leech_LSeries_zeros_near_M3_unbounded (δ := 1 / 1000) (by norm_num) T
  refine ⟨s, ?_, hT, ?_⟩
  · norm_num at h1 ⊢; linarith
  · rw [a_eq_leechCoeff]; exact h0

end FrustratedOptimality.Leech

#print axioms FrustratedOptimality.Leech.a_small
#print axioms FrustratedOptimality.Leech.leech_zeta_has_zero_beyond_abscissa
#print axioms FrustratedOptimality.Leech.leech_zeta_infinitely_many_zeros_beyond_abscissa
