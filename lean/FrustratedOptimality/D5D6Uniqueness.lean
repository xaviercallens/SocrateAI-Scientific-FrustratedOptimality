/-
  D5_D6_Uniqueness.lean — corollaires D5, D6 et U1
  Dépôt cible : triangular-universal-optimality-lean

  STATUT : NON COMPILÉ (Mathlib indisponible dans l'environnement de rédaction).
  Les noms Mathlib (`riemannZeta`, `RiemannHypothesis`,
  `DirichletCharacter.LFunction`) sont à confirmer au premier `lake build`.

  Vérifié numériquement (14 déc. 2026, Python exact + mpmath) :
  * r_A2(n) = 6 · Σ_{d∣n} χ₋₃(d) pour tout 1 ≤ n ≤ 3000 ;
  * Σ' Q^{-2} → 6 ζ(2) L(2, χ₋₃) = 7.71114573… (somme partielle à n ≤ 3000 : 7.70994) ;
  * Leech : (65520/691)(σ₁₁(n) − τ(n)) = 0, 196560, 16773120 pour n = 1, 2, 3.

  Discipline des tiers :
  * D5 et D6 importent RH / GRH en HYPOTHÈSES explicites. Quand l'archive
    d'Alpöge est importée, remplacer chaque hypothèse par son théorème et
    vérifier `#print axioms` (attendu : propext, Classical.choice, Quot.sound).
  * Le contenu mathématique réel est dans S1–S2 (identification de l'énergie),
    pas dans D5 lui-même, qui est une conséquence courte.
-/
import Mathlib

open Complex

namespace TriangularUO

/-! ## Partie A2 -/

section A2

/-- Nombre de représentations de n par la forme d'Eisenstein m² + mk + k².
Les bornes `|m|, |k| ≤ n` suffisent car Q(m,k) ≥ (3/4)·max(m²,k²). -/
noncomputable def rA2 (n : ℕ) : ℕ :=
  ((Finset.Icc (-(n : ℤ)) n ×ˢ Finset.Icc (-(n : ℤ)) n).filter
    (fun v => v.1 ^ 2 + v.1 * v.2 + v.2 ^ 2 = (n : ℤ))).card

/- Le caractère de Dirichlet non trivial modulo 3 (c'est χ₋₃ : il n'y en a que deux). -/
variable (χ : DirichletCharacter ℂ 3) (hχ : χ ≠ 1)

include hχ in
/-- S1 (arithmétique, cœur combinatoire). Formule de Dirichlet pour ℤ[ω] :
r(n) = 6 Σ_{d∣n} χ₋₃(d). Voie conseillée : ℤ[ω] est principal, unités d'ordre 6,
factorisation des premiers selon p mod 3. Contrôle : `decide` pour n ≤ 50. -/
theorem rA2_eq_six_sum_divisors (n : ℕ) (hn : 0 < n) :
    (rA2 n : ℂ) = 6 * ∑ d ∈ n.divisors, χ (d : ZMod 3) := by
  sorry

/-- Carré de la longueur de base du réseau triangulaire de densité un :
a² · (√3/2) = 1, donc a² = 2/√3. -/
noncomputable def a2Scale : ℝ := 2 / Real.sqrt 3

/-- Prolongement méromorphe de l'énergie de Riesz E(s) = Σ' |x|^{-s} du réseau
triangulaire de densité un. Pôle en s = 2, qui est le seuil de D1b. -/
noncomputable def a2EnergyCont (s : ℂ) : ℂ :=
  ((a2Scale : ℂ) ^ (-s / 2)) * 6 * riemannZeta (s / 2) *
    DirichletCharacter.LFunction χ (s / 2)

include hχ in
/-- S2 (analytique). Pour Re s > 2, la somme sur le réseau converge (D1b)
et vaut le prolongement. Preuve : regrouper par n = Q(v), appliquer S1,
puis le produit de Dirichlet des séries ζ et L (Mathlib : `LSeries_mul`). -/
theorem a2Energy_hasSum (s : ℂ) (hs : 2 < s.re) :
    HasSum
      (fun v : {v : ℤ × ℤ // v ≠ 0} =>
        (((a2Scale * ((v.1.1 ^ 2 + v.1.1 * v.1.2 + v.1.2 ^ 2 : ℤ) : ℝ)) : ℝ) : ℂ)
          ^ (-s / 2))
      (a2EnergyCont χ s) := by
  sorry

/-- D5. Sous RH et GRH pour χ₋₃, tous les zéros de l'énergie de Riesz prolongée
du réseau triangulaire dans la bande 0 < Re s < 2 sont sur la droite Re s = 1.
Esquisse : le facteur d'échelle et 6 ne s'annulent pas ; un zéro de ζ(s/2) ou
de L(s/2) dans 0 < Re(s/2) < 1 a Re(s/2) = 1/2. Fermable sans nouvelle maths. -/
theorem D5_riesz_zeros_on_one_line
    (hRH : RiemannHypothesis)
    (hGRH : ∀ w : ℂ, DirichletCharacter.LFunction χ w = 0 →
      0 < w.re → w.re < 1 → w.re = 1 / 2) :
    ∀ s : ℂ, a2EnergyCont χ s = 0 → 0 < s.re → s.re < 2 → s.re = 1 := by
  intro s h hre0 hre2
  unfold a2EnergyCont at h
  have hpos : (0 : ℝ) < a2Scale := by unfold a2Scale; positivity
  have hne : (a2Scale : ℂ) ≠ 0 := by exact_mod_cast hpos.ne'
  have hscale : (a2Scale : ℂ) ^ (-s / 2) ≠ 0 := by
    rw [Ne, Complex.cpow_eq_zero_iff]
    exact fun hh => hne hh.1
  have hre : (s / 2).re = s.re / 2 := by simp
  rcases mul_eq_zero.1 h with h | h
  · rcases mul_eq_zero.1 h with h | h
    · rcases mul_eq_zero.1 h with h | h
      · exact absurd h hscale
      · norm_num at h
    · have h1 : (s / 2).re = 1 / 2 := by
        refine hRH (s / 2) h ?_ ?_
        · rintro ⟨n, hn⟩
          have h2 := congrArg Complex.re hn
          have hn0 : (0 : ℝ) ≤ n := Nat.cast_nonneg n
          simp at h2
          linarith
        · intro h2
          have h3 := congrArg Complex.re h2
          simp at h3
          linarith
      rw [hre] at h1
      linarith
  · have h1 := hGRH (s / 2) h (by rw [hre]; linarith) (by rw [hre]; linarith)
    rw [hre] at h1
    linarith

end A2

/-! ## Partie E8 (contrôle : deux droites, RH seul suffit) -/

section E8

/-- Prolongement de Σ'_{x ∈ E8} (|x|²/2)^{-s} = 240 ζ(s) ζ(s−3)
(θ_{E8} = E₄ = 1 + 240 Σ σ₃(n) qⁿ). -/
noncomputable def e8EnergyCont (s : ℂ) : ℂ :=
  240 * riemannZeta s * riemannZeta (s - 3)

/-- D6. Sous RH seule, les zéros dans 0 < Re s < 4 sont sur Re s = 1/2 ou Re s = 7/2.
PIÈGE : on exclut s = 1. Le vrai produit y est fini et non nul (pôle de ζ(s)
fois zéro trivial ζ(−2)), mais Mathlib donne à `riemannZeta 1` une valeur
finie conventionnelle, donc la définition ci-dessus vaut 0 en s = 1. -/
theorem D6_e8_zeros_on_two_lines (hRH : RiemannHypothesis) :
    ∀ s : ℂ, e8EnergyCont s = 0 → s ≠ 1 → 0 < s.re → s.re < 4 →
      s.re = 1 / 2 ∨ s.re = 7 / 2 := by
  intro s h hs1 hre0 hre4
  unfold e8EnergyCont at h
  rcases mul_eq_zero.1 h with h | h
  · rcases mul_eq_zero.1 h with h | h
    · norm_num at h
    · left
      refine hRH s h ?_ hs1
      rintro ⟨n, hn⟩
      have h2 := congrArg Complex.re hn
      have hn0 : (0 : ℝ) ≤ n := Nat.cast_nonneg n
      simp at h2
      linarith
  · right
    have h3 : (s - 3).re = 1 / 2 := by
      refine hRH (s - 3) h ?_ ?_
      · rintro ⟨n, hn⟩
        have h2 := congrArg Complex.re hn
        simp at h2
        rcases Nat.eq_zero_or_pos n with rfl | hpos
        · apply hs1
          have h4 : s = (s - 3) + 3 := by ring
          rw [h4, hn]
          norm_num
        · have h5 : (1 : ℝ) ≤ n := by exact_mod_cast hpos
          linarith
      · intro h2
        have h3 := congrArg Complex.re h2
        simp at h3
        linarith
    simp at h3
    linarith

end E8

/-! ## U1 — unicité parmi les réseaux (Montgomery 1988), INCONDITIONNEL -/

section U1

/-- Fonction thêta d'une forme quadratique binaire réelle a m² + b m n + c n². -/
noncomputable def thetaForm (a b c α : ℝ) : ℝ :=
  ∑' v : ℤ × ℤ, Real.exp (-Real.pi * α * (a * v.1 ^ 2 + b * v.1 * v.2 + c * v.2 ^ 2))

/-- U1 (Montgomery, Glasgow Math. J. 1988, « Minimal theta functions »).
Parmi les formes réduites (0 ≤ b ≤ a ≤ c) de même discriminant que A2
(ac − b²/4 = 3/4), la thêta est minimale exactement en (1, 1, 1), pour tout α > 0.
Tier B (littérature) tant que la preuve Lean n'est pas close. Par Bernstein,
on en déduit l'unicité de A2 parmi les réseaux pour tout potentiel CM non constant. -/
theorem U1_montgomery_unique
    (a b c α : ℝ) (hα : 0 < α) (hred : 0 ≤ b ∧ b ≤ a ∧ a ≤ c)
    (hdisc : a * c - b ^ 2 / 4 = 3 / 4) :
    thetaForm 1 1 1 α ≤ thetaForm a b c α ∧
      (thetaForm a b c α = thetaForm 1 1 1 α → a = 1 ∧ b = 1 ∧ c = 1) := by
  sorry

end U1

end TriangularUO
