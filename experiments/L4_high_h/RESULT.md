# RESULT L4 — hauteurs h ≥ 10 : premier tour (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Pré-enregistrement : `PREREG.md` (étiquette `prereg/L4`),
figé avant le calcul. Sorties : `out/scan_*.txt` (balayage Rust), `out/l4.txt` (certification) ; les nombres ci-dessous
en sont copiés. **Non vérifié par une autre famille de modèles.** Aucun palier posé.

## Verdicts des prédictions figées
- **L4-a : MANQUÉE.** Un zéro certifié à droite du zéro réel, avec certificat réel complet, pour h = 10, 12, 13 ;
  rien pour h = 14, 16, 18 jusqu'à t = 10⁶. Mon estimation était trop optimiste : j'avais compté la taille de ζ à
  atteindre et oublié le coût de l'argument (il faut une valeur réelle **négative**), qui domine.
- **L4-b : TENUE.** Rien pour h = 46 jusqu'à 10⁶.
- h = 22, 25, 30 (sans prédiction) : rien.

## Ce qui est établi (sous réserve de vérification)
| h | zéro réel | zéro complexe certifié (carré de demi-côté 10⁻⁵) | écart | boîtes Z < 0 | conclusion |
|---|---|---|---|---|---|
| 10 | 11,514527294 | 11,524475279 + 3210,086175 i | +0,009948 | 241, 0 non décidée | infinité de changements de signe |
| 12 | 11,610969403 | 11,621285010 + 143713,305957 i | +0,010316 | 189, 0 non décidée | infinité |
| 13 | 11,645992054 | 11,650345334 + 735838,928055 i | +0,004353 | 177, 0 non décidée | infinité |
Par l'argument de L3 (Landau), M_h change donc de signe une infinité de fois pour h = 10, 12 et 13, bien qu'on n'en
voie qu'un seul jusqu'à 10⁶. Avec L3 : **toutes les hauteurs de 2 à 13**. L'intuition « pour h ≥ 10 le signe ne change
plus » est fausse au moins jusqu'à 13.

## Ce qui reste ouvert
h = 14, 16, 18, 22, 25, 30, 46 : aucun zéro trouvé à droite du zéro réel pour t ≤ 10⁶ ; **non tranché**, ce n'est pas
une absence. Comptes de candidats du balayage (palier X, pas un comptage certifié) sur 2 000 < t ≤ 10⁶ : environ 22 150
pour h = 10, 43 pour h = 12, 1 pour h = 13, 0 au-delà : la rareté croît très vite avec h.
Attendu, non prouvé : par analogie avec Borchsenius–Jessen (1948) pour ζ et avec Lee (2014) et Lamzouri (2021) pour
les fonctions d'Epstein binaires (voir PREREG), des zéros existeraient dans toute bande 11,5 < Re s < 12, donc à
droite du zéro réel pour toute hauteur, et M_h changerait de signe une infinité de fois pour **tout** h. Pour h = 46
il faudrait |ζ| ≈ 10,6 avec un argument π à Re > 0,91 : hors de portée de tout balayage. La voie est une preuve
(théorème de densité de type Bohr pour ce produit eulérien), pas un calcul. Non faite ici.

## Contrôles (tous passent, `out/l4.txt`)
K1 évaluateur Rust contre Arb en 6 points : écart au plus 2,6·10⁻⁴ (seuil 0,1) ; K2 témoin positif : tour perdu
signalé à t = 1379,42 sur la droite 11,48 (`out/k2_scan.txt`) ; K3 témoin négatif : aucun événement sur la droite 12,5
(`out/k3_scan.txt`) ; K4 zéro connu de h = 10 : un tour, carré décalé : zéro tour ; K5 mutant du certificat réel :
3 673 boîtes non décidées.

## Écarts au pré-enregistrement et incidents
- Le PREREG disait « sans terme correctif ». Le premier essai donnait un écart de 0,15 à t ≈ 1400 (au-dessus du seuil
  de K1). J'ai ajouté le premier terme correctif de Riemann–Siegel, écrit pour une abscisse quelconque et **vérifié
  seulement par comparaison numérique** (mpmath, 6 points), pas par une référence. Il ne sert qu'à l'étage 1.
- Troncatures des séries rapides réduites (200 → 48 termes, 40 → 16) après un premier passage sur 2 000–20 000 ;
  mêmes événements (`out/scan_2e3_2e4.txt` contre `out/scan_2e3_2e4_b.txt`, 0 différence).
- Le balayage ne compte pas les zéros de façon fiable : jusqu'à 2 981 pas à forte variation d'argument pour h = 10.
  Sans conséquence : seul un zéro certifié compte.
- Les valeurs du zéro réel viennent de L3 (9 décimales) ; la marge exigée est 10⁻⁴.

## Suite
`ADDENDUM_1.md` : second balayage de 10⁶ à 10⁷ (lancé, plusieurs heures), prédiction L4-c figée avant.

## Demande de vérification
Recertifier les trois zéros complexes par un outil indépendant ; refaire les boîtes réelles ; relire l'argument
(celui de L3) ; juger la formulation de « ce qui reste ouvert ».
