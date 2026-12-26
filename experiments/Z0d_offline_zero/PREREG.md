# PREREG Z0-d — zéro hors de la droite critique pour x² + 5y² (nouveau tour, 26 déc. 2026)

Producteur : Claude (Fable 5.2). Fait suite à Z0-c2 (non concluant ; erreur de conception écrite dans
`../Z0_dedekind_vs_epstein/RESULT.md`). Ce n'est pas une relance : la question change.

**Recherche de l'existant.** Z0-c2 a montré que Z_{Q₁} ne s'approche pas de zéro pour 1,02 ≤ σ ≤ 1,60,
t ≤ 200. De mémoire (†, à relire : Balanzario–Sánchez-Ortiz, Math. Comp. 2007 ; Bombieri–Ghosh 2011),
pour la fonction de Davenport–Heilbronn les zéros de partie réelle > 1 sont très hauts et collés à 1,
alors qu'un zéro hors droite *dans la bande critique* apparaît vers t ≈ 85,7 (σ ≈ 0,81). Pour le
pare-feu, un zéro hors de la droite Re s = 1/2 suffit : c'est lui qui montre qu'une zêta d'Epstein
isolée n'obéit pas à une hypothèse de Riemann.

**Méthode (applicabilité cochée).** Z_{Q₁} = ζ·L(χ₋₂₀) + L(χ₋₄)·L(χ₅), identité vérifiée exactement
jusqu'à 10⁴ (Z0-c) ; évaluation en boules (python-flint) valable dans tout le plan sauf s = 1.

**Estimation grossière avant de figer.** Par analogie avec Davenport–Heilbronn (premier zéro hors droite
vers t ≈ 86), et parce que les deux termes ont des tailles comparables dans la bande : au moins un zéro
hors droite attendu pour t ≤ 200. Marge : je fige « au moins 1 », pas un nombre.

**Fenêtre et grille (fixées).** σ ∈ {0,550 ; 0,575 ; … ; 1,000}, t ∈ ]0 ; 200] au pas 0,05 ; affinage
par Newton ; un candidat compte si |Re s − 1/2| ≥ 0,03.

**Prédictions figées.**
- **Z0-d1.** Au moins un zéro de Z_{Q₁} avec 0,53 ≤ Re s ≤ 1 et 0 < Im s ≤ 200, **certifié** :
  enroulement 1 (à 0,01 près) sur un carré de demi-côté 0,005 qui ne touche pas la droite Re s = 1/2,
  toutes les boules du bord excluant 0.
- **Z0-d2 (symétrie, contrôle de cohérence).** Chaque zéro certifié ρ a un partenaire en 1 − ρ̄
  (équation fonctionnelle) : |Z_{Q₁}(1 − ρ̄)| < 10⁻⁸ en flottant.
- Si aucun candidat : « non concluant », avec la fenêtre.

**Contrôles (tous exécutés).**
- Témoin positif de la chaîne : enroulement 1 autour du premier zéro de ζ (1/2 + 14,134725i) pour la
  somme 2·ζ·L(χ₋₂₀), qui a un produit eulérien.
- Témoin négatif : carré décalé de 0,02 vers la droite : enroulement 0.
- Non-vacuité : le balayage doit retrouver ce même zéro de ζ sur la droite σ = 1/2 pour la somme
  (grille étendue à σ = 0,5 pour ce seul contrôle).
