# PISTE2 — voisins de Kneser en dimension 16 (22 décembre 2026)

**Nature.** Reproduction d'un résultat publié (Chenevier–Lannes, arXiv:1409.7616, théorème A), par construction exhaustive.
Prédictions figées avant calcul (`PREREG_PISTE2.md`), tirées de la littérature lue juste avant : le calcul n'est pas à l'aveugle.
Arithmétique entière exacte (PARI), 112 secondes. Producteur unique (Claude) ; aucune relecture par un tiers.

## Ce qui a été fait
Pour E8+E8 et pour D16+, les 32 895 classes singulières non nulles de L/2L ont été énumérées. Pour chacune, le 2-voisin a été
construit, contrôlé (pair, déterminant 1, 480 racines), puis identifié par l'indice de son réseau de racines (1 : E8+E8 ; 2 : D16+).
Aucune anomalie sur 65 790 voisins.

## Résultats
| Départ | voisins E8+E8 | voisins D16+ | total |
|---|---|---|---|
| E8+E8 | 14 670 | 18 225 | 32 895 |
| D16+ | 12 870 | 20 025 | 32 895 |

- R1, R2 tenues (nombres exacts de Chenevier–Lannes).
- R3 tenue exactement : depuis E8+E8, le type de la classe décide. (0, s) : 270, tous E8+E8 ; (r, r') : 14 400, tous E8+E8 ;
  (s, s') : 18 225, tous D16+. Cette décomposition n'a pas été lue dans la littérature ; elle est sans doute connue.
- R4 tenue : 18 225 × 286 = 12 870 × 405 = 5 212 350 (symétrie des masses).
- R5 tenue : valeurs propres 32 895 et 1 800 ; 1 800 = tau(2)·(1+2+4+8) + 2^4+2^5+2^6+2·2^7+2^8+2^9+2^10, avec tau(2) = −24.
- R6 tenue : 691 divise 1 + p^11 − tau(p) pour p = 2, 3, 5, 7.

## Ce que cela apporte (lecture, palier C)
1. **Où entre le Frobenius.** L'opération « modifier le réseau en p » a pour valeur propre non triviale un nombre bâti sur tau(p).
   Or tau(p) est la trace du Frobenius en p sur la représentation galoisienne attachée à Delta (Deligne). C'est le sens classique
   et précis du lien entre « modification en p » et « Frobenius en p » : il passe par les valeurs propres, pas par un changement
   d'échelle du réseau.
2. **Pourquoi 691 en dimension 16.** Les nombres de voisins sont entiers parce que 691 divise 1 + p^11 − tau(p) : la congruence
   de Ramanujan. Le même Delta qui force le mélange en dimension 24 gouverne ici la répartition des voisins.
3. **De loin, de près.** Les deux réseaux ont les mêmes séries thêta jusqu'au genre 3 (Chenevier–Lannes, (3.2)) ; leur différence
   est le vecteur propre de valeur propre 1 800.
4. **Le « rêve » de la piste 3 est corrigé.** Passer au dual partiel changé d'échelle est l'involution d'Atkin–Lehner des réseaux
   (Quebbemann–Rains, arXiv:math/0301308) ; les réseaux qu'elle fixe sont les réseaux modulaires (Quebbemann). Ce n'est pas une
   structure de chtouca : c'est une involution, cousine de l'involution de Fricke sur les formes modulaires.
5. **Deux changements d'échelle à ne pas confondre.** Le flot de Scholze change l'échelle de la norme sur l'espace de base
   (l'espace de Berkovich des entiers). Le changement d'échelle d'un réseau euclidien agit sur la métrique d'un fibré. Rien de ce
   qui est calculé ici ne relie les deux.

## Existant à citer
Chenevier, Lannes, arXiv:1409.7616 et le livre « Automorphic forms and even unimodular lattices » (Springer) ; Quebbemann, Rains,
arXiv:math/0301308 ; Rains, Sloane, arXiv:math/0207294 (réseaux modulaires) ; arXiv:2503.22895 (réseaux modulaires critiques dans
le modèle à cœur gaussien, résumé lu seulement : à regarder pour le dépôt sur l'optimalité).
