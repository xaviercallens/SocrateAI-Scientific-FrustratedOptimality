# PREREG WENG5 — qu'est-ce qui choisit les bonnes moyennes ? (22 décembre 2026, 18 h 50)

Mécanisme candidat (classique, Hermite–Biehler / de Branges ; c'est aussi, d'après nos souvenirs non vérifiés, le type d'argument de
Lagarias–Suzuki) : pour une moyenne symétrique, F(s) = E(s) + E(3/2 − s), avec la « moitié »
E(s) = ∫_1^∞ (G(t) − M) t^(s−1) dt − M/s, G = moyenne des fonctions thêta, coupure au point autodual du flot t = 1.
Sur la droite, E(3/2 − s) est le conjugué de E(s), donc F = 2 Re E. Si E n'a aucun zéro dans Re s > 3/4 (et domine son reflet
là-bas), tous les zéros de F sont sur la droite. E se calcule sans perte de précision (pas de compensation).

Prédiction P : pour chaque moyenne [a ; √2/a] du balayage WENG3, « E n'a aucun zéro dans 3/4 < Re s < 6, 1 ≤ Im s ≤ 42 »
⇔ « F a ses 19 zéros sur la droite ». Même test sur le réseau autodual seul (m.c.c., 4 zéros hors de la droite) : E doit y avoir
au moins un zéro à droite.
Contrôle : F reconstruit par 2·Re E(3/4 + iT) doit avoir les mêmes changements de signe que dans WENG3.
P est réfutée par un seul cas en désaccord. Si P tient, ce qui choisit les bonnes moyennes est la position des zéros de la moitié E.
