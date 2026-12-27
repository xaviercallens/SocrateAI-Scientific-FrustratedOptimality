# PREREG L3 — changements de signe en nombre infini pour h = 2 à 9 (argument de Landau), 27 déc. 2026

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant le calcul. Aucun palier posé.
Origine : idée du vérificateur de L2 (agy, `experiments/L2_four_bets/verify_agy/REPORT.md`, pari B7). Ce tour est donc
une **contre-vérification** de son affirmation, avec un certificat, et on l'écrit. Rien n'est présenté comme nouveau :
le théorème de Landau date de 1905 et l'argument est celui qu'on applique à la fonction de Mertens.

## Objets
Z_h(s) = Σ a(n) n^(−s) = K ζ(s) ζ(s−11) + (24h − K) L(Δ, s), K = 65520/691 ; 1/Z_h(s) = Σ m(n) n^(−s) ;
M_L(x) = Σ_{n ≤ x} m(n) (définition de F22 et de `N3_rightmost_zero/n3b.py`).

## Argument (à faire relire)
1. 1/Z_h(s) = s ∫₁^∞ M_L(x) x^(−s−1) dx pour Re s assez grand.
2. Landau : si M_L garde un signe constant pour x ≥ x₀, l'abscisse de convergence σ_c de cette intégrale est un point
   singulier (réel) de la fonction. 1/Z_h est méromorphe ; ses singularités sont les zéros de Z_h. Donc σ_c est un zéro
   réel de Z_h, et tout zéro ρ de Z_h vérifie Re ρ ≤ σ_c.
3. Donc : s'il existe un zéro ρ certifié et si Z_h n'a aucun zéro réel σ ≥ Re ρ, alors M_L change de signe une infinité
   de fois.
4. Pas de zéro réel pour σ > 12 : a(n) > 0 pour tout n (Deligne : |τ(n)| ≤ d(n) n^(11/2) ≤ 2 n⁶ ; K n¹¹ > 244 n⁶ dès
   n ≥ 2 quand |24h − K| ≤ 122 ; a(1) = 24h > 0). En s = 12, Z_h a un pôle. Sur [12 − 10⁻³ ; 12) :
   ζ(u) < 1 + 1/(u − 1) pour 0 < u < 1, d'où K ζ(σ) ζ(σ−11) < −999 K, qui l'emporte sur |24h − K| · 1,08.
5. Reste [Re ρ − 10⁻³ ; 12 − 10⁻³] : à certifier, Z_h(σ) < 0 sur chaque boîte (boules Arb).

## Prédictions figées
- **L3-a** : pour h = 2, 3, 4, 5, 6, 7, 8, 9, avec le meilleur zéro complexe certifié du dépôt (N3 pour t ≤ 1000, B8 pour
  1000 < t ≤ 2000 ; borne gauche du carré de certification), le point 5 se certifie sur toutes les boîtes.
  Échec : une boîte non décidée après 6 bissections, pour l'un des huit h.
- **L3-b** : pour chacune des dix valeurs h ≥ 10, Z_h a un zéro réel dans ]11 ; 12[ situé à droite de tous les zéros
  complexes certifiés du dépôt ; l'argument ne conclut donc pas. Échec : un h ≥ 10 où il conclut.
- Estimation : les deux tiennent (les nombres du vérificateur le disent ; je ne les ai pas recalculés).

## Contrôles
- C1 : mon évaluateur réel de Z_h contre K·L(Δ,s)·(G(s) − w_h) calculé par `N3_rightmost_zero/n3_arb.py` en 3 points réels.
- C2 : zéros réels du vérificateur retrouvés par bissection : 11,352356682 (h = 8), 11,445335562 (h = 9),
  11,514527294 (h = 10), à 10⁻⁸.
- C3 mutant : avec un zéro complexe fictif placé à gauche du zéro réel (Re ρ = 11,40 pour h = 9), le point 5 doit
  **échouer** (il y a un zéro réel dans l'intervalle).
- C4 : a(n) > 0 vérifié en entiers pour n ≤ 4000 et les 18 valeurs de h (ne remplace pas l'argument du point 4).
