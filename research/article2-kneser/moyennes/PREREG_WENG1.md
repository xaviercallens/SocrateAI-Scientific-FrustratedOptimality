# PREREG WENG1 — moyenne de la zêta d'Epstein sur la zone stable du chemin de Bain (22 décembre 2026, 18 h 10)

Nature : flânerie (palier R visé au mieux). Inspiré de la zêta de Weng (intégrale sur les réseaux semistables), **mais ce n'est pas
la construction de Weng** : nous moyennons sur une tranche à un paramètre (famille tétragonale centrée BCT(r), covolume 1),
pas sur tout l'espace des réseaux semistables de rang 3. Littérature lue : résumés seulement (Weng ; Lagarias–Suzuki math/0412039 ;
Weng–Zagier PNAS 2020 ; Connes math/9811068). Non vérifié : que personne n'ait étudié une telle moyenne ou un pont pour un réseau seul.

Objet : Λ_r(s) = π^(-s) Γ(s) Z_r(s), Z_r la zêta d'Epstein de BCT(r) normalisé (covolume 1). Équation fonctionnelle :
Λ_r(s) = Λ_{r*}(3/2 − s), avec BCT(r)* semblable à BCT(sqrt2/r). Pôles en 0 et 3/2 seulement.
Moyenne : F(s) = ∫ Λ_r(s) dr/r sur la zone stable [1/sqrt2 ; 2], invariante par r -> sqrt2/r (mesure dr/r invariante).
Calcul par moyenne des fonctions thêta (linéaire), puis intégrale de Mellin. Flottant double (palier X).
Fenêtre : 1 <= Im s <= 40, -1,5 <= Re s <= 3,0 (symétrique autour de 3/4). Droite critique : Re s = 3/4.
Comptage : principe de l'argument sur des sous-rectangles ; zéros sur la droite par changements de signe (quand la fonction y est réelle).

Prédictions :
W1 (contrôle) F(s) = F(3/2 − s) à 1e-9 près ; Λ_1(s) = Λ_sqrt2(3/2 − s) à 1e-9 près.
W2 (contrôle) Λ du réseau autodual (r = 2^(1/4)) et F sont réels sur la droite critique (|Im|/|.| < 1e-9).
W3 (le rêve) tous les zéros de F dans la fenêtre sont sur la droite critique. Réfutée par un seul zéro hors de la droite.
W4 chaque réseau isolé r ∈ {0,85 ; 1 ; 2^(1/4) ; sqrt2 ; 1,7} a au moins un zéro hors de la droite critique dans la fenêtre.
Observation sans prédiction : zéros « rebelles » (Re s > 3/2) des réseaux isolés.
Témoin négatif : moyenne sur [0,75 ; 1,3] (zone non invariante) : W1 doit échouer.
Contrôles numériques : nombre de zéros entier (écart < 0,05) ; résultat stable quand on double les points de quadrature.
