# PREREG PISTE2 — voisins de Kneser en dimension 16 (22 décembre 2026, 17 h 35)

Nature : flânerie ; **reproduction d'un résultat publié**, pas une recherche de nouveauté. Les prédictions ci-dessous viennent de la
littérature lue juste avant (donc le calcul n'est pas à l'aveugle) :
- G. Chenevier, J. Lannes, « Formes automorphes et voisins de Kneser des réseaux de Niemeier », arXiv:1409.7616, théorème A :
  dans la base (E8+E8, E16), T_p = c16(p)·Id + (1+p+p^2+p^3)·(1+p^11−tau(p))/691 · [[−405, 286],[405, −286]] ;
  N_2(E8+E8, E16) = 18225 ; |O(E8+E8)|/|O(E16)| = 405/286.
- H.-G. Quebbemann, E. Rains, arXiv:math/0301308 : involutions d'Atkin–Lehner sur les réseaux (dual partiel changé d'échelle) ;
  réseaux modulaires (Quebbemann, années 1990).

Calcul : construire **tous** les 2-voisins de E8+E8 et de D16+ (un par classe singulière non nulle de L/2L), vérifier que chacun est
pair unimodulaire avec 480 racines, et l'identifier par le nombre de composantes de son système de racines (2 : E8+E8 ; 1 : D16+).

Prédictions figées :
R1. Chaque réseau a 32895 = 2^15 + 2^7 − 1 voisins.
R2. Depuis E8+E8 : 14670 voisins E8+E8 et 18225 voisins D16+. Depuis D16+ : 12870 voisins E8+E8 et 20025 voisins D16+.
R3. Depuis E8+E8, le type de la classe (a, b) décide : (0, s) et (r, r') donnent E8+E8 (270 + 14400), (s, s') donne D16+ (18225),
    où r désigne une classe de racine de E8/2E8 (120 classes) et s une classe de norme 4 (135 classes). (Décomposition de Claude,
    non lue dans la littérature : c'est la seule prédiction qui ne soit pas une reproduction.)
R4. Symétrie des masses : 18225 × 286 = 12870 × 405.
R5. Valeurs propres 32895 et 1800 ; 1800 = tau(2)·15 + 2^4+2^5+2^6+2·2^7+2^8+2^9+2^10, avec tau(2) = −24.
R6. 691 divise 1 + p^11 − tau(p) pour p = 2, 3, 5, 7 (Ramanujan) : c'est ce qui rend entiers les nombres de voisins.
Contrôles : tout voisin non pair, non unimodulaire ou sans 480 racines = échec du code ; témoin : E8+E8 et D16+ eux-mêmes
doivent être reconnus (2 et 1 composantes).
