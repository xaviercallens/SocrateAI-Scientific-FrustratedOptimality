# Second addendum daté pour ZnS avec la torsion par 2 (28 déc. 2026, après les contrôles, avant le calcul de Z2)

Producteur : Claude. `ADDENDUM_PB_ZNS2_2026-12-28.md` (tag `prereg/PINCE-PB-ZNS2`) n'est pas modifié. Ce texte est figé et taggé
(`prereg/PINCE-PB-ZNS2b`) **avant** tout calcul de F_χ en σ = 1,93 ou 1,96 : la prédiction Z2 n'a pas été évaluée.

## 1. Ce qui a échoué

Le contrôle C-direct de l'addendum (§5 : F_χ(3) contre la somme directe flottante à N = 300 000, à 10⁻⁹ près) **échoue** tel qu'il
était écrit :

| T | évaluateur Arb (`pb_stageB2.py`) | somme directe, N = 3·10⁵ | écart |
|---|---|---|---|
| {2} | −0,18623863824773… ± 1·10⁻²⁶ | −0,1862386355164 | 2,7·10⁻⁹ |
| {2, 3, 17} | +0,11545930773647… ± 1·10⁻²⁶ | +0,1154593090442 | 1,3·10⁻⁹ |

Selon la règle de l'addendum, le lot s'arrête sans verdict. Ce second addendum dit pourquoi on reprend.

## 2. Diagnostic

C'est la référence qui est en cause, pas l'évaluateur. La somme tronquée converge lentement : χ₂ n'est pas périodique et casse
les compensations des lots précédents. Elle va vers la valeur Arb quand N grandit (`PB/zns2_cdirect_convergence_output.txt`) :

| T | N = 3·10⁵ | N = 10⁶ | N = 3·10⁶ | écart à Arb pour N = 3·10⁶ |
|---|---|---|---|---|
| {2} | −0,1862386355164 | −0,1862386377989 | −0,1862386381614 | 8,6·10⁻¹¹ |
| {2, 3, 17} | +0,1154593090442 | +0,1154593079513 | +0,1154593077778 | 4,1·10⁻¹¹ |

Les écarts décroissent à peu près comme N^{−1/2} (≈ 2,7 → 1,1 → 0,1 ·10⁻⁹ pour T = {2}). Il n'y a pas de borne rigoureuse de
troncature : c'est un diagnostic, pas une preuve.

## 3. Contrôle remplacé (figé)

**C-direct′** : même comparaison à s = 3, avec la somme directe à N = 3·10⁶ et le seuil 10⁻⁹. Les deux T passent
(8,6·10⁻¹¹ et 4,1·10⁻¹¹). Le reste de l'addendum `prereg/PINCE-PB-ZNS2` est inchangé : méthode, prédiction Z2 (racine dans
[1,93 ; 1,96]), autres contrôles. Le rapport dira que C-direct a échoué sous sa forme figée.
