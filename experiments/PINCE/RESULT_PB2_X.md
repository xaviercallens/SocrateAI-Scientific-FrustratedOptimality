# PB2, étage X (angles complexes) : résultat (28 déc. 2026)

Producteur : Claude. Protocole figé avant calcul : `ADDENDUM_PB2_X_2026-12-28.md`, tag `prereg/PINCE-PB2-X`. Flottant, **aucun
certificat**, aucun palier posé. **V2 due** (VR-27).

PB2 (PREREG, pari 50/50) : « avec des angles complexes, Re s₀ ≥ 1,85 pour NaCl ».

## 1. Résultats (`PB/x_complex.py`, sorties `PB/x_complex_*_output.txt` et `.json`)

| Cristal | σ_R (étage X réel) | σ_C(200 000) | σ_C(100 000) | dérive | σ_C − σ_R |
|---|---|---|---|---|---|
| NaCl | 1,8028 | **1,8510** | 1,8509 | 1·10⁻⁴ | +0,048 |
| CsCl | 2,1281 | 2,1348 | 2,1345 | 3·10⁻⁴ | +0,007 |
| ZnS | 1,9422 (T = {3, 17, 2} : 1,9492 certifié) | 1,9966 | 1,9953 | 1,3·10⁻³ | +0,05 |
| A₂ (contrôle) | — | — | aucun zéro | — | — |

Les phases au zéro sont stables entre les deux N (à 0,01·π près, sauf p = 19 pour NaCl et p = 29 pour ZnS, à 0,05·π).

## 2. Lecture figée (§3 du protocole)

- **NaCl : σ_C ≥ 1,85 pour les deux N.** L'étage X va dans le sens de PB2, **de justesse** : la marge est de 1·10⁻³, dix fois la
  dérive. PB2 reste non tranchée : seul un certificat (étage B) peut la trancher.
- **Contrôle positif** passé : σ_C ≥ σ_R pour les trois cristaux.
- **Contrôle négatif A₂** passé. Le premier passage ne couvrait que [1,75 ; 2,40] (le script gardait la grille des cristaux,
  **écart au protocole**). Rejoué ensuite sur toute la fenêtre figée [1,05 ; 2,40], N = 100 000 : aucun zéro
  (`PB/x_complex_a2_100000_lo1.05_output.txt`).
- **Bras concurrent** (« les phases n'apportent rien », σ_C − σ_R < 0,005) : il **perd** pour NaCl et ZnS. Pour CsCl, +0,007 : il
  perd aussi, mais de peu.

## 3. Ce que cela dit, et ce que cela ne dit pas

- Si un certificat confirme, la pince de NaCl passe de [1,79 ; 2,24] à [1,85 ; 2,24], celle de ZnS de [1,93 ; 2,200] à
  [1,99 ; 2,200]. Celle de CsCl gagne peu.
- σ_C(N) est une **minoration heuristique** : la recherche peut manquer des zéros, et le lissage de Riesz à N fini déplace les zéros.
  La dérive N/2 → N est petite, mais ce n'est pas une borne d'erreur.
- Le zéro de NaCl a des phases génériques, loin de ±1 : la torsion n'est plus réelle. L'étage B devra certifier un zéro complexe,
  par exemple par l'indice d'un lacet (principe de l'argument) autour du point trouvé, à σ fixé ≥ 1,85. C'est un autre outil que
  l'IVT réel des certificats actuels, et il demande un nouveau protocole figé.

## 4. Reproduire

`python3 -I PB/x_complex.py nacl 200000` (≈ 27 min sur un cœur ; CsCl et ZnS ≈ 8 min). Graine fixe 20261228.
