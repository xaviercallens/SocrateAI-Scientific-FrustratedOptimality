# RESULT_PB — lot PB de « Pince », étage X et conception de l'étage B (28 déc. 2026)

Producteur : Claude (machine de Xav). PREREG `prereg/PINCE` (sha256 ad87494ed4f984b3…). Aucun palier posé. V2 (agy, 28 déc.) : **accept_with_notes** (`PB/V2_agy/REPORT.md` ; notes N1–N3 traitées, voir `PB/EVALUATOR.md` §6).
`paper/` non touché. **Rien n'est certifié dans ce lot** : c'est l'étage X (flottant) et la conception chiffrée de l'étage B.

## Verdict court

- **Porte 0 passée** (`PB/literature.md`). Righetti, Théorème B : un zéro d'une série tordue dans un demi-plan de convergence
  absolue donne des zéros de Z de parties réelles aussi proches qu'on veut. Bohr 1918 n'a pas été lu.
- **Étage X** (`PB/x_scan.py`, N = 200 000, poids de Riesz, configurations réelles ±1 sur les 10 et 12 premiers premiers ;
  `PB/x_few.py` pour peu de premiers tordus) :

| cristal | plus grand changement de signe réel σ_R | dérive N contre N/2 | premiers à −1 | demi-plan certifié (article 1) | zéro certifié le plus à droite |
|---|---|---|---|---|---|
| NaCl | 1,8028 | +0,0002 | 3, 5, 11, 17, 29 | 2,24 | 1,7521 |
| CsCl | 2,1281 | +0,0001 | 7, 11, 17, 19, 23, 31 | 2,310 | 1,8549 |
| ZnS | 1,9422 | +0,0027 | 2, 3, 17 | 2,200 | 1,7617 |

  Si ces racines se certifient, chaque cristal gagne une mâchoire basse **au-dessus de son zéro connu**. Pour CsCl, l'écart à son
  demi-plan tombe à 0,18. Avec un seul premier tordu (11), CsCl monte déjà à 1,883.
- **Contrôle négatif A₂** (`PB/x_a2.py`) : 0 des 1024 configurations ne change de signe sur [1,05 ; 2,4]. La prédiction était 0 :
  le détecteur de l'étage X ne voit pas d'artefact de troncature sur un produit eulérien.
- **Évaluateur de l'étage B** (`PB/EVALUATOR.md`). Les évaluateurs du dépôt ne passent pas sous σ ≈ 2,2 pour un poids non périodique.
  La relation de Hecke de r₃ (vérifiée par force brute, n ≤ 4000) réduit une torsion réelle à au plus 3^{|T|} sommes de réseau à poids
  **périodique** de période Π_{p∈T} p. La formule de torsion à un premier, F = Z − 2E₁/((1 − p^{−2s})(1 − p^{1−2s})), est contrôlée
  en flottant (écart max 5,8·10⁻¹³). Ces sommes se traitent par la méthode thêta–Mellin de `F22c`, et le certificat d'une racine
  réelle se fait par les valeurs intermédiaires.
- **Porte de coût : passée sur le papier.** Le chiffrage donne NaCl q = 81 345, quelques heures-cœur par point σ, et CsCl / ZnS
  quelques minutes. C'est sous les 72 h-cœur, mais ce n'est **pas mesuré**. L'étage B reste à écrire.

## Prédictions (lecture d'étage X seulement, aucune n'est tranchée)

- **PB1** (NaCl, zéro certifié Re s₀ ≥ 1,79) : non tranchée. L'étage X donne 1,8028. **Pas à l'aveugle** : la configuration est
  exactement celle de l'estimation du PREREG (0.3, « 1,803 »).
- **PB2** (angles complexes, ≥ 1,85) : non testée.
- **PB3** (écart NaCl > 0,30) : l'étage X donne 2,24 − 1,803 = 0,44, ce qui va dans le sens de PB3. Non tranchée.
- **PB4** (l'ordre en bas diffère de l'ordre en haut) : l'étage X donne CsCl > ZnS > NaCl en bas, contre CsCl > NaCl > ZnS en haut.
  Les ordres diffèrent, donc PB4 irait dans le bon sens. CsCl serait le plus haut des deux côtés : le PREREG disait ne pas le prédire.
  CsCl et ZnS n'avaient pas été estimés avant le gel : sur eux, l'étage X est à l'aveugle.

## Contrôles du PREREG (état au dry run)

| contrôle | état |
|---|---|
| Positif : Leech, θ*, mâchoire basse dans [12,925 ; 12,9264] | tenu par la chaîne de Leech (`F8-A3` : 12,92634170047…, recalculé par deux V2 de PA). La chaîne des cristaux ne s'applique pas à Leech (pas de poids thêta). |
| Négatif : A₂, aucun zéro certifié avec Re s ≥ 1,05 | étage X tenu (0/1024) ; étage B à faire |
| Non-vacuité : θ = 0 redonne 1,75209738616538 + 9,41645709877172 i | étage B à faire. Le zéro est complexe, donc invisible sur l'axe réel ; l'étage X ne voit aucun changement de signe réel à θ = 0, comme attendu. |
| Mutant : queue sous-estimée de moitié refusée | étage B à faire |

## P4 (énoncé du pont, à relire par Xav)

`lean/Harmonic/BohrBridge.lean` : `Statement : Prop`, avec deux mutants énoncés. Il compile (`PB/BohrBridge_compile_output.txt`)
et **rien n'est prouvé**. Aucune preuve ne sera écrite avant la relecture de l'énoncé par Xav.

## Non fait

L'étage B (aucun certificat) ; PB2 avec des angles complexes ; la source écrite de la relation de Hecke (vérifiée seulement par
force brute) ; Bohr 1918.

Reproduire : `python3 -I PB/x_scan.py nacl 200000` (et `cscl`, `zns` ; environ 35 min **par cristal** sur 2 cœurs, depuis `experiments/PINCE/PB/`, où les JSON sont écrits) ; `python3 -I PB/x_few.py <cristal> 100000`
(avec `RMIN=4 RMAX=6` pour la seconde passe NaCl) ; `python3 -I PB/x_a2.py 200000` ; `python3 -I PB/hecke_check.py` ; `python3 -I PB/hecke_formula_check.py`.
