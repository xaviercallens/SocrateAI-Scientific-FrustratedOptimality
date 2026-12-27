# ADDENDUM 1 à L7 — 27 déc. 2026, après le pilote de comptage, avant toute somme

Rédigé avec l'assistance d'une IA. Le PREREG n'est pas modifié. Le pilote (`out/pilot_300_20000.txt`, aucune somme
calculée) donne, pour 300 < Im ρ ≤ 20 000 : 20 879 zéros à droite de 11,30 (tours perdus : 20 879), 16 380 à droite de
11,35, 9 097 à droite de 11,40, 2 897 à droite de 11,4454, 320 à droite de 11,50, 20 à droite de 11,55, aucun à droite
de 11,60. Environ un zéro par unité de hauteur à droite de 11,30 : un million jusqu'à 10⁶.
Décision permise par le PREREG (« le bord gauche peut être déplacé vers la droite après un pilote ») :
- bord gauche du recensement haut : **11,42** (au lieu de 11,30) ; droites 11,42 ; 11,4454 ; 11,50 ; 11,55 ; 11,60 ;
  11,65 ; 11,70 ; deux départs de Newton par tour perdu (six dans le pilote) ;
- raison : vers y = 60 à 80, un zéro en 11,40 pèse e^(−0,045 y) ≈ 0,04 à 0,07 fois son résidu, un zéro en 11,55 pèse
  e^(+0,105 y) ≈ 500 à 4 000 fois ; les zéros à gauche de 11,42 ne peuvent pas décider du croisement. Leur effet est
  mesuré sur la fenêtre du pilote (somme avec et sans eux), et rapporté ;
- le recensement bas (Im ρ ≤ 600, boules) garde le bord 10,5 : il sert au témoin K-c, où les petits x comptent.
