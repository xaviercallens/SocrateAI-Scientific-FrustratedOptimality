# Seuil de frustration des Niemeier — prédiction figée (18 déc. 2026, 15:20, avant tout calcul)

Objet : G(s) = ζ(s)ζ(s−11)/L(Δ,s) = ∏_p R_p(p^{-it}) pour σ > 12 ; zéro rebelle de Z_h ⇔ G = w_h = 1 − 24h/K.
Ensemble des valeurs (Bohr) : log V(σ) = Σ_p C_p(σ), avec C_p = log R_p(cercle unité), courbes symétriques par
rapport à l'axe réel. Critère d'enveloppe convexe : si le point cible P_h = (log|w_h|, 0) pour w_h > 0, ou
(log|w_h|, π) pour w_h < 0, est hors de Σ conv(C_p), il n'y a pas de zéro sur la droite Re s = σ.
σ_conv(h) := sup{σ : P_h ∈ Σ conv C_p(σ)}.

Prédictions :
- P1 (trois régimes, selon la position de la cible) : h = 0 limité par le trou intérieur (σ_conv(0) nettement
  au-dessus du vrai sup, ≥ 13) ; h = 2, 3 limités par le bord gauche (module minimal), σ_conv(h) = racine de
  m(σ) = w_h ; h ≥ 4 limités par la portée de l'argument, σ_conv(h) ≤ 12,035.
- P2 : σ_conv(2) ∈ [12,435 ; 12,582] (entre la borne inférieure certifiée et U(2) de F21).
- P3 : σ_conv(3) ≤ 12,199 (U(3) de F21), à 0,01 près.
- P4 : σ_conv(4) < 12,01 ; σ_conv(h) croît avec h pour h ≥ 4 et reste < 12,035.
- P5 : les courbes C_p sont convexes pour tout p (vérifié p ≤ 100) ; sinon le critère reste une borne supérieure.
Échec si : P2 hors intervalle, P3 au-delà de 12,21, ou σ_conv(h ≥ 4) > 12,035.
Palier visé : X (calcul flottant, queue des premiers par le théorème des nombres premiers).
