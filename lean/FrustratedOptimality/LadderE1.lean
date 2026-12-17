/-
  Ladder_E1.lean — Échelon 1 : Stepanov–Bombieri sur F_q[X]
  ---------------------------------------------------------
  But : isoler le lemme exact où le Frobenius fournit la multiplicité
  « gratuitement », puis énoncer ce qu'un objet sur ℤ devrait fournir
  pour jouer le même rôle (spécification E2).

  STATUT (17 déc. 2026) : les énoncés typent ; aucun n'est démontré (8 `sorry`).
  Seul changement pour typer : `: ℕ` ajouté dans `MultiplicityEngine.divisible`
  (LL-15). Reste à faire : clore les `sorry` dans l'ordre.

  Règles autoresearch :
  * ce fichier est FIGÉ côté énoncés ; seules les preuves changent ;
  * métrique = nombre de théorèmes sans `sorry`, sans nouvel axiome
    (vérifier avec `#print axioms`) ;
  * S1–S6 sont des exercices Mathlib ; S7 est le vrai théorème ;
    E2 est une spécification, pas un théorème.
-/
import Mathlib

open Polynomial

namespace Ladder.E1

variable {F : Type*} [Field F] [Fintype F]
variable (p : ℕ) [Fact p.Prime] [CharP F p]

/-! ## Bloc A — Le Frobenius tue la dérivée -/

/-- S1. Une puissance p-ième a une dérivée nulle.
Piste : `Polynomial.derivative_pow`, `CharP.cast_eq_zero`. -/
theorem derivative_pow_char (g : F[X]) :
    derivative (g ^ p) = 0 := by
  sorry

/-- S2. Les puissances p-ièmes se comportent comme des constantes. -/
theorem derivative_mul_pow_char (a b : F[X]) :
    derivative (a * b ^ p) = derivative a * b ^ p := by
  sorry

/-- S3. Idem pour toutes les dérivées itérées. C'est LE lemme :
dans `a * b ^ p`, seul `a` paie le coût de la dérivation. -/
theorem iterate_derivative_mul_pow_char (k : ℕ) (a b : F[X]) :
    derivative^[k] (a * b ^ p) = derivative^[k] a * b ^ p := by
  sorry

/-! ## Bloc B — De la dérivée à la multiplicité -/

/-- S4. Annulation des m premières dérivées (m ≤ p) ⇒ zéro d'ordre m.
La borne `m ≤ p` est essentielle : au-delà il faut les dérivées de Hasse.
Piste : chercher `rootMultiplicity` et `iterate_derivative` dans Mathlib. -/
theorem pow_dvd_of_iterate_derivative_eval_eq_zero
    (f : F[X]) (x : F) (m : ℕ) (hm : m ≤ p)
    (h : ∀ k < m, (derivative^[k] f).eval x = 0) :
    (X - C x) ^ m ∣ f := by
  sorry

/-- S5. Comptage : beaucoup de zéros multiples ⇒ grand degré. -/
theorem card_mul_le_natDegree
    (f : F[X]) (hf : f ≠ 0) (S : Finset F) (m : ℕ)
    (h : ∀ x ∈ S, (X - C x) ^ m ∣ f) :
    m * S.card ≤ f.natDegree := by
  sorry

/-! ## Bloc C — Le Frobenius fixe les points rationnels -/

/-- S6. Sur les points de F_q, `b ^ q` et `b` prennent la même valeur.
Piste : `FiniteField.pow_card`. -/
theorem eval_pow_card (b : F[X]) (x : F) :
    (b ^ Fintype.card F).eval x = b.eval x := by
  sorry

/-! ## Bloc D — Le théorème cible -/

open Classical in
/-- S7. Borne de Stepanov pour la courbe hyperelliptique y² = f(x).
ATTENTION : la constante `4 * d` et l'hypothèse sur `q` sont des
valeurs de travail à calibrer contre Stepanov (1969) / Bombieri (1974).
L'agent peut affaiblir la constante, jamais l'exposant 1/2. -/
theorem stepanov_hyperelliptic
    (f : F[X]) (hsq : Squarefree f) (hodd : Odd f.natDegree)
    (hq : 4 * f.natDegree ^ 2 < Fintype.card F) :
    |(((Finset.univ : Finset (F × F)).filter
        (fun xy => xy.2 ^ 2 = f.eval xy.1)).card : ℝ)
      - (Fintype.card F : ℝ)|
      ≤ 4 * (f.natDegree : ℝ) * Real.sqrt (Fintype.card F) := by
  sorry

end Ladder.E1

/-! ## Spécification E2 — ce que la « bonne définition » doit fournir sur ℤ

Version naïve, à la Tchebychev. Un « moteur de multiplicité » produit,
pour chaque taille `x` et multiplicité `m`, un entier non nul :
* divisible par `p ^ m` pour tout premier `p ≤ x` ;
* de taille au plus `m * (x + erreur)`, avec erreur ≈ x/m + m.

Avec m ≈ √x cela donnerait θ(x) ≤ x + O(√x).
`n!` échoue : ses parties entières coûtent autant que le terme principal.

Cette structure est volontairement trop naïve (pas de poids lissés, pas
de minoration, pas de caractères). Son rôle : servir de cible que toute
définition candidate (chtouca absolu, relèvement de Frobenius, …) doit
au moins instancier.
-/
namespace Ladder.E2

structure MultiplicityEngine where
  /-- l'objet auxiliaire, pour la taille `x` et la multiplicité `m` -/
  aux : ℕ → ℕ → ℤ
  nonzero : ∀ x m, aux x m ≠ 0
  divisible : ∀ x m p : ℕ, p.Prime → p ≤ x → (p : ℤ) ^ m ∣ aux x m
  small : ∃ C : ℝ, ∀ x m : ℕ, 0 < m → m ^ 2 ≤ x →
    Real.log |(aux x m : ℝ)| ≤ (m : ℝ) * ((x : ℝ) + C * ((x : ℝ) / m + m))

/-- E2.1. Un moteur donne la borne de Tchebychev à l'exposant 1/2. -/
theorem chebyshev_sqrt_of_engine (E : MultiplicityEngine) :
    ∃ C : ℝ, ∀ x : ℕ, 1 ≤ x →
      (∑ p ∈ (Finset.range (x + 1)).filter Nat.Prime, Real.log p)
        ≤ (x : ℝ) + C * Real.sqrt x := by
  sorry

end Ladder.E2
