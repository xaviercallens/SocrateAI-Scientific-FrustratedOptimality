# PREREG WENG2 — la zone stable est-elle nécessaire ? (22 décembre 2026, 18 h 30)

Suite de WENG1 (même code `weng1b.py`, 2 500 nœuds, δ = 0,35 ; même fenêtre 1 ≤ Im s ≤ 40). Moyennes de Λ_r avec la mesure dr/r :
Z1 [0,5 ; 2√2]      symétrique, déborde largement de la zone stable
Z2 [0,85 ; √2/0,85] symétrique, à l'intérieur de la zone stable
Z3 [1,1 ; √2/1,1]   symétrique, étroite autour du point autodual
Z4 deux points seulement : Λ_1 + Λ_√2 (cubique centré + faces centrées, la plus petite moyenne symétrique)
Z5 [0,707 ; 2] avec un poids non uniforme mais symétrique, w(r) = 1 + cos²(log(r/2^(1/4)))  (contrôle de la mesure)

Prédictions (a priori honnêtes ; je n'en suis pas sûr) :
P1 Z2, Z3, Z5 : tous les zéros sur la droite.
P2 Z1 : tous les zéros sur la droite (je parie que c'est la symétrie, pas la stabilité, qui fait le travail).
P3 Z4 : au moins un zéro hors de la droite (deux points ne suffisent pas).
Si P2 tient, la conclusion « la stabilité ramène l'harmonie » de WENG1 est fausse : c'est la symétrie par la dualité.
Contrôles : équation fonctionnelle à 1e-9 pour chaque moyenne ; comptages entiers ; changements de signe = total quand tout est sur la droite.
