# PB2, étage X (angles complexes) : résultat (28 déc. 2026)

Producteur : Claude. Protocole figé avant calcul : `ADDENDUM_PB2_X_2026-12-28.md`, tag `prereg/PINCE-PB2-X`. Flottant, **aucun
certificat**, aucun palier posé. V2 agy (VR-27, commit 1b77fcd) : **accept_with_notes** (§5).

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

## 5. V2 agy (VR-27) : accept_with_notes

Rapport : `PB/V2_agy_PB2/REPORT.md`. Lecture de l'étage X jugée saine.
- **Zéros confirmés avec un code indépendant** : NaCl, σ = 1,85, N = 200 000 et 100 000, depuis nos phases et depuis 128 départs
  aveugles. Le zéro est transverse : jacobienne de rang 2, et l'existence d'un zéro exact de F_N est prouvée en Arb 256 bits par
  l'opérateur de Krawczyk sur une tranche à deux phases. agy trouve le même sommet : σ_C(200 000) = 1,8510167, σ_C(100 000) =
  1,8509050. C'est un pli (nœud-col), et aucun zéro n'est trouvé au-dessus (1,853 à 1,93). CsCl 2,1347841, ZnS 1,9967092.
- **Dépendance en N** : σ_C croît avec N, de façon monotone, pour tous les ordres de lissage de Riesz (0 à 3), vers une même limite
  extrapolée ≈ 1,85118. Le lissage abaisse σ_C, il ne fabrique pas le zéro.
- **Nombre de premiers** : avec les 10 premiers premiers (p ≤ 29, comme dans le PREREG), σ_C = 1,85079, encore ≥ 1,85 ; avec 14
  (p ≤ 43), 1,8709. σ_C à 12 premiers n'est donc qu'une minoration de ce que permet le tore entier.
- **Écarts au protocole et notes**, tous mineurs sauf F1 (moyen) :
  - F1 : A₂ ne couvrait pas d'abord [1,05 ; 1,75) ni N = 200 000. Depuis, je l'ai rejoué sur [1,05 ; 2,40] à N = 100 000 avec les
    65 départs, et agy à N = 50 000, 100 000 et 200 000 avec 16 départs : aucun zéro, min |F|/|F|_ref ≥ 0,116.
  - F2 : `x_complex.py` a été modifié après le résultat (option de borne basse, pour le seul A₂) dans un commit au message qui ne
    le disait pas, avec une sortie vide et une étiquette « [1,75 ; 2,40] » codée en dur. Le texte est corrigé et la sortie est écrite.
  - F3 : la règle d'arrêt (quatre pas sans zéro au-dessus du dernier) et le départ chaud ne sont pas dans le protocole figé.
  - F4 : |F|_ref est lissé dans le code, pas dans le protocole ; la tolérance du code est donc un peu plus stricte.
  - F5 : 12 premiers contre 10 dans le PREREG (verdict inchangé à 10) ; comparaison faite au seul σ_R(200 000) (à chaque N, l'écart
    reste ≥ 0,0065) ; l'affichage à 4 décimales donnait « ≥ 1,8509 (pas de zéro à 1,8509) ».
- **Proposition de certificat (étage B)**, faite par agy :
  - Sur les seuls premiers impairs p ≤ 37, σ_C plafonne à 1,84535 < 1,85. Il faut donc soit 2 dans T, ce qui crée un pôle en
    s = 3/2 comme pour ZnS, soit un premier de plus.
  - agy recommande T* = {3, 5, 11, 17, 29, 41}, sans 2 et donc sans pôle. On y a σ_C ≈ 1,8609, et le module q = 3 335 145.
  - Méthode : à σ₀ = 1,855 fixé, une boule de Newton–Kantorovich sur une tranche à deux phases, évaluée en un seul point. Les
    intégrales thêta ne dépendent pas des phases : on les calcule une fois, puis chaque évaluation est un produit scalaire en O(q).
    Prototype certifié par agy sur q = 165 ; coût estimé ≈ 2 h-cœur en Rust.
  - Cela demande un nouveau protocole figé.
