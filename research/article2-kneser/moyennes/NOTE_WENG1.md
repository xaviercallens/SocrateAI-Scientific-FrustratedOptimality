# WENG1 — moyenne de la zêta d'Epstein sur la zone stable du chemin de Bain (22 décembre 2026)

Palier X (flottant double, deux réglages concordants). Producteur unique ; aucune relecture.

| Fonction | zéros dans la fenêtre (1 ≤ Im s ≤ 40) | sur la droite Re s = 3/4 | hors de la droite | rebelles (Re s > 3/2) |
|---|---|---|---|---|
| **Moyenne F sur la zone stable [1/√2 ; 2], mesure dr/r** | 19 | **19** | **0** | 0 |
| Témoin : moyenne sur [0,75 ; 1,3] (non invariante) | 19 | 1 | 18 | 0 |
| r = 2^(1/4) (m.c.c., autodual) | 18 | 14 | 4 | 0 |
| r = 1 (cubique centré) | 18 | 0 | 18 | 2 |
| r = √2 (faces centrées) | 18 | 0 | 18 | 0 |
| r = 0,85 | 18 | 0 | 18 | 0 |
| r = 1,7 | 18 | 0 | 18 | 1 |

Contrôles : équation fonctionnelle de F tenue à 1e-10 ; Λ_1(s) = Λ_√2(3/2 − s) à 4e-12 ; F et le m.c.c. réels sur la droite
(1e-14) ; témoin négatif : équation fonctionnelle violée (erreur 4,6) ; comptages entiers ; F : 19 changements de signe sur la droite
= 19 zéros au total, donc tous sur la droite.

Verdict : W1 tenue, W2 tenue, **W3 tenue dans la fenêtre**, W4 tenue (chaque réseau isolé a des zéros hors de la droite, y compris le m.c.c.).

Lecture (palier C) : chaque réseau isolé est frustré (zéros hors de la droite, parfois rebelles). La moyenne sur la zone stable,
symétrique par la dualité, a tous ses zéros sur la droite dans la fenêtre. La moyenne sur une zone non symétrique ne l'a pas.

Limites : fenêtre finie (Im s ≤ 40), flottant ; un seul choix de mesure (dr/r) ; une tranche à un paramètre, pas la zêta de Weng.
Existant probable : Lagarias et Suzuki (math/0412039) montrent l'hypothèse de Riemann pour des intégrales de séries d'Eisenstein
contre des mesures positives ; un argument du même type peut expliquer ce résultat. À lire avant toute affirmation de nouveauté.
Questions ouvertes : la zone stable est-elle nécessaire, ou toute zone symétrique suffit-elle ? (test suivant : [0,5 ; 2,83]) ;
même chose sur une moyenne pondérée non uniforme.
