# RESEARCH_DIRECTIONS.md

## 1. Optimalité frustrée : deux indices

- **Géométrique** : une dimension est non frustrée si une seule configuration minimise
  l'énergie pour tout potentiel complètement monotone (2 conditionnel, 8, 24).
- **Arithmétique** : φ(L) = sup{Re ρ : ζ_L(ρ) = 0} − d/2, avec ζ_L(s) = Σ |x|^{-2s}.
  - A2 : ζ_A2 ∝ ζ_{Q(√−3)}(s). φ ≤ 0 sans condition ; φ = −1/2 sous GRH.
  - E8 : ζ_E8 ∝ ζ(s)ζ(s−3). φ ≤ 0 sans condition ; φ = −1/2 sous RH.
  - Leech : φ ≥ 0,37 (certifié, F1).
- **Question ouverte** : quels réseaux de petite dimension ont φ ≤ 0 ? Conjecture de
  travail (Tier C) : exactement ceux dont la série thêta est une forme propre de Hecke
  (pas une combinaison). À tester sur D4, K12, réseaux de Barnes–Wall.

## 2. Corollaires conditionnels (fichier `D5D6Uniqueness.lean`, section du papier)

- D5 : zéros de l'énergie de Riesz de A2 sur une seule droite (RH + GRH χ₋₃).
- D6 : zéros de E8 sur deux droites (RH seul).
- Le réseau carré vérifie aussi D5 : ce n'est pas une signature d'optimalité.

## 3. Unicité

- U1 (L) : unicité parmi les réseaux, Montgomery 1988 + Bernstein.
- U2 (conditionnel) : unicité parmi les configurations périodiques, via égalité dans la
  borne LP + Fejes Tóth. Déjà publié par Faulhuber–Petersen
  (arXiv:2611.06278) : ne pas revendiquer.
- U3 (prouvé) : pas d'unicité en général — joints de grains entre deux demi-plans tournés.
- U4 (C) : l'unicité correcte porte sur la corrélation de paires.

## 4. Corollaires des annonces d'OpenAI (12 déc. 2026, non vérifiés hors fichiers Riemann)

- Schanuel ⇒ e et π algébriquement indépendants (annexe pédagogique).
- abc explicite ⇒ Fermat effectif, Brocard, premiers non-Wieferich.

## 5. La « bonne définition » d'Alpöge (en attente de publication)

- Intuition retenue : chtoucas absolus sur Spec ℤ (seul item sans fichier dans
  l'archive du 7 déc.). La dérivation arithmétique (δ-anneaux) en est l'ombre :
  δ(x) = (φ(x) − xᵖ)/p.
- Échelle `LadderE1.lean` : Stepanov–Bombieri sur F_q[X], lemme clé
  `derivative(a · bᵖ) = derivative(a) · bᵖ`.
- Spécification `MultiplicityEngine` (E2) : multiplicité m ≈ √x à tous les premiers
  pour un coût linéaire en m.
- Budget : 1 jour maximum avant publication ; ensuite lecture de la définition avec E2
  comme grille.

## 6. Pistes ouvertes à F1

- Étendre la recherche (t ≤ 200) : **fait**, 14 zéros certifiés (`certificate_ext.json`), Re ρ entre 12,0146 et 12,459 ; pas de conclusion sur sup Re ρ.
- Borne supérieure numérique Re ρ ≤ 13,411 (dominance du terme n = 2, `dominance.py`), à certifier.

### Verdict F1-rev (partiel, 14 déc. 2026 ; détails : `literature/F1_revue.md`)
**Partiel.** Existence de zéros dans Re s > 12 : attendue (Davenport–Heilbronn, Bohr ; Strömbergsson–Södergren pour presque tout réseau, arXiv:1305.1333). Aucun article trouvé sur le Leech ; Steuding 2007 écrit que rien de précis n'est connu. Valeurs explicites et certificat : non trouvés. Sans zbMATH/MathSciNet : à confirmer.

**Corrigé par F4 (16 déc. 2026 ; `literature/F4_revue.md`, `literature/F4_VERIFY.md`, LL-13).** « Aucun article trouvé sur le Leech » était faux : l'existence d'une infinité de zéros dans Re s > 12 est démontrée par Nakamura–Pańkowski (*J. Math. Anal. Appl.* 433 (2016), cor. 1.6) ; Proskurin (*Zap. Nauchn. Semin. POMI* 404 (2012)) a calculé 3,2·10⁶ zéros (Im s ≤ 1 845 107, parties réelles dans [11,13 ; 12,85]), non certifiés, sans table. Restent à nous, dans la limite des recherches : les certificats Arb de zéros explicites, la borne certifiée 13,412, l'encadrement certifié de sup Re ρ. Verdict recommandé : « partiellement connu ».
- Formaliser en Lean le corollaire de Bohr (infinité de zéros) à partir d'un zéro.
- Lien avec Strömbergsson–Södergren (sup des parties réelles pour un réseau aléatoire) :
  Leech se comporte-t-il comme un réseau générique ? **F3 (Tier C) : non.** En unités σ/24 il est entre 0,529 et 0,559, soit
  environ le 6e à 12e percentile de la loi limite (médiane 0,83) ; voir `experiments/F3_generic_prediction/README.md`.
