# P-C, étage 0 : σ*(NaCl) par la structure de Hecke — résultat (29 déc. 2026)

Producteur : Claude (XAVGAMSRV). Pré-enregistrement `PREREG_PC0.md` (tag `prereg/SIGMA-PC-0`), addendum daté
`ADDENDUM_PC0_a1.md` (tag `prereg/SIGMA-PC-0a1`, figé avant P = 401, 797, 1597). Aucun palier n'est posé ; V2 agy : voir la fin.
`paper/` n'est pas touché.

## Réponse courte

1. **Structure (identité S, tenue exactement pour n ≤ 2·10⁵).** Pour σ > 3/2 et tout point φ du tore de Bohr,
   Z_φ(s) = (1 − χ(4)4^{−s})^{−1} Π_{p impair} [(1 − χ(p)²p^{−2s})(1 − pχ(p)²p^{−2s})]^{−1} · G_φ(s),
   où la série réduite G n'a de coefficients qu'en u·m·k² (u ∈ {1, 2, 4}, m impair sans carré, k impair sans carré premier à m) :
   g(mk²) = −r₃(m)μ(k)J(−m,k), g(4mk²) = 2r₃(m)μ(k)J(−m,k), g(2mk²) = r₃(2m)μ(k)J(−2m,k).
   Les zéros rebelles de NaCl sont exactement ceux de G, **une somme infinie de produits eulériens**
   Σ_m r₃(m)χ(m)m^{−s}/L(2s, (−m/·)) (avec un bloc 2-adique), dont les poids r₃(m) sont des nombres de classes (Gauss).
   La dérivation repose sur (H) (prouvée, `PINCE/PB/HECKE.md`) et sur r₃(4n) = r₃(n). L'identité est probablement classique
   (Borwein–Choi ; fonction zêta de Shintani des formes binaires) : rien n'est revendiqué pour elle.
2. **Estimation numérique de σ* (palier X).** Le plus grand σ où G s'annule sur le tore des premiers ≤ P :

   | P | 41 | 97 | 199 | 401 | 797 | 1597 |
   |---|---|---|---|---|---|---|
   | σ_max (N = 2·10⁵) | 1,8701 | 1,8972 | 1,9173 | 1,9252 | 1,9307 | 1,9344 |
   | σ_max (N = 10⁵) | 1,8700 | 1,8971 | 1,9171 | 1,9250 | 1,9305 | — |

   Pour P = 41, c'est déjà **au-dessus** du zéro certifié 1,855 et de l'étage X de PB2 (1,851) : la recherche suit le pli de la
   variété des zéros (SLSQP) au lieu de balayer σ. La croissance ralentit à chaque doublement de P (incréments 0,020 ; 0,008 ;
   0,0055 ; 0,0037). Extrapolation **a posteriori** (non figée) sur les trois derniers points : σ* ≈ 1,94 (± 0,01 selon le modèle).
   Ce n'est pas une valeur de σ*, c'est un ordre de grandeur : la pince certifiée reste [1,855 ; 2,24].
3. **Lecture.** Le vrai σ* est probablement près de 1,94. L'écart restant de la pince certifiée est surtout du côté haut
   (2,24 contre ≈ 1,94). Le prochain gain certifié doit venir de la borne haute.

## Notes des prédictions figées

| prédiction | énoncé | issue |
|---|---|---|
| P1 | identité S exacte, n ≤ 2·10⁵ (85 %) | **tenue** : 0 écart ; les bras faux (a) J(m,k), (b) facteur 1, (c) μ omis échouent (14 295, 17 829, 19 084 écarts) |
| P3a | σ_max(41) ≥ 1,853 (90 %) | **tenue** : 1,8701 |
| P3b | σ_max(41) ∈ [1,855 ; 1,90] (70 %) | **tenue** |
| P3c | Δ(199 − 41) ∈ [0,005 ; 0,06] (55 %) | **tenue** : 0,0472 |
| P3d | σ_max(199) < 2,0 (90 %) | **tenue** |
| H_sat (bras concurrent) | Δ(199 − 41) < 0,002 ; puis (a1) σ_max(797) − σ_max(199) < 0,01 | **perd** les deux fois (0,047 ; 0,0134, de peu) |
| A1 | σ_max(401) ∈ [1,930 ; 1,942] (70 %) | **perdue** : 1,9252 |
| A2 | σ_max(797) ∈ [1,945 ; 1,962] (65 %) | **perdue** : 1,9307 |
| A3 | σ_max(1597) ∈ [1,955 ; 1,985] (60 %) | **perdue** : 1,9344 |
| A4 | M1 (puissance) plus proche que M2 (log) (50 %) | tenue, mais les deux surestiment ; le tassement est plus fort que les deux modèles |
| bras faux de croissance | σ_max(1597) ≥ 2,24 ⇒ bug | ne mord pas |

Les modèles d'a1, ajustés sur trois points, extrapolaient mal : c'est un échec de prévision, écrit tel quel. Il dit que la
croissance de σ_max(P) se tasse vite, donc que σ* est proche des valeurs déjà trouvées.

**Prédiction d'origine de P-C** (« non en l'état ; borne haute analytique < 2,24 possible, 30 % ») :
- premier membre **tenu** : H_sat perd, σ* dépend de premiers arbitrairement grands ; G est une somme infinie de produits eulériens,
  hors du cadre fini de Bombieri–Ghosh (Th. 7). Pas de σ* exact par Kershner en l'état.
- second membre : la dominance d'un terme de G donne 2,2736 en flottant (contre 2,2895 pour Z) : pas < 2,24 par cette voie.
  La voie « boîtes sur G » n'est pas faite (étage 1 proposé).

## Contrôles (tous verts)

- A₂ (6ζ(s)L(s, χ₋₃), produit eulérien) : aucun zéro trouvé depuis 64 départs à σ ∈ {1,05 ; 1,2 ; 1,5 ; 1,8}.
- C-Z (seconde main, sur les coefficients b de NaCl) : σ_max(41) = 1,8700 contre 1,8701 pour G (tolérance 0,005).
- Dérive N = 10⁵ → 2·10⁵ : au plus 2·10⁻⁴ (tolérance 0,01). Elle est toujours positive : σ_max(N → ∞) est un peu plus haut.
- Point certifié de PB2 : |G_N|/Σ|g n^{−σ}| = 9,4·10⁻⁶ (N = 2·10⁵), 2,4·10⁻⁵ (N = 10⁵), < 10⁻³ requis ; sur Z : 5,8·10⁻⁵.
- Résidu relatif des zéros retenus : ≤ 7·10⁻¹¹.
- Les 64 (ou 16) départs donnent chaque fois la même valeur à 10⁻⁴ près. Cela ne prouve pas que le maximum est global.

## Écarts déclarés

- Boucle chaude en numpy vectorisé, pas en Rust (déclaré au gel) ; aucun calcul n'a dépassé 10 min par départ.
- 16 départs au lieu de 64 pour P ≥ 401 (addendum a1).
- Message de commit du gel : marque d'ordre d'octets en tête (encodage PowerShell) ; sans effet sur le contenu.
- Coût : 1,4 h-cœur de recherche (somme des durées des 13 calculs), plus le test d'identité ; plafond 6 h-cœur ; priorité BelowNormal.

## Ce que cela ne dit pas

- Rien de certifié de nouveau : 1,9344 est un zéro flottant d'une série tronquée et lissée (palier X).
- L'extrapolation σ* ≈ 1,94 est a posteriori et dépend du modèle.
- Le maximum trouvé par SLSQP pourrait être local en grande dimension (251 phases pour P = 1597).

## Propositions (chacune à pré-enregistrer à part)

- **Étage 1A, borne haute certifiée sur G** : arbre de boîtes de F33 appliqué à g (le contrôle F33 réutilisable), avec le bloc
  2-adique traité exactement. Prédiction à figer après l'estimation standard ; bras faux intégré : toute borne < 1,9344 contredit
  un zéro flottant robuste et signale un bug.
- **Étage 1B, borne basse certifiée > 1,855** : certifier un zéro de σ ≈ 1,86–1,87 sur un tore où l'évaluateur Ψ de PB2 reste
  calculable (q produit de 6 à 7 premiers). Prédiction : σ_max sur T* ∪ {un premier} ≥ 1,86.
- **Étage 1C, théorie** : un modèle aléatoire (nombres de classes comme rayons) pour prévoir σ* sans calcul, à confronter au 1,94.
