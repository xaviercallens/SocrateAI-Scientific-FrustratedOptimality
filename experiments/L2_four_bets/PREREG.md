# PREREG L2 — quatre paris rapides (moitié « réseaux » d'une série de huit), 27 déc. 2026

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant tout calcul. Aucun palier posé.
Méthode : huit paris courts, chacun avec une prédiction figée, un critère d'échec et un contrôle ; puis vérification par
une autre famille et choix des trois meilleurs. Les quatre autres paris (potentiels de paires) sont dans le dépôt
SocrateAI-Scientific-FrustratedMatter, `prereg/Z_four_bets.md`. Rien ne sera présenté comme nouveau sans recherche.

## B3 — les zéros « les plus à droite » de h = 8 à 46 forment une seule courbe
Existant : N3 (`experiments/N3_rightmost_zero/`) a certifié, pour h = 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46, un zéro
de hauteur 898,7 à 899,0 ; N3 dit « le même brin » sans l'avoir testé.
Prédiction : en suivant par continuité le zéro de G(s) = w quand w va de w₈ à w₄₆ (Newton, pas de 1/20 en h), on tombe
sur chacun des 11 autres zéros certifiés à moins de 10⁻⁶. Échec : un seul écart plus grand, ou un Newton qui diverge.
Estimation : tient. Contrôle : la même continuation avec le mutant τ(2) = +24 doit manquer les cibles.

## B4 — les 11 paires « hors domaine » du sel gemme chargé (L1) sont en fait exclues
Existant : L1 laisse 11 paires non tranchées. Pari déductif, pas un calcul : par le théorème de Bohr (une série de
Dirichlet bornée sur Re s > θ y converge uniformément, et l'abscisse de convergence absolue dépasse d'au plus 1/2 celle
de convergence uniforme), la série du sel gemme, dont l'abscisse absolue est 3/2, n'est bornée sur aucun demi-plan
Re s ≥ θ avec θ < 1. Le binôme P y étant borné, l'hypothèse du lemme demande σ₀ − r ≥ 1, donc σ₀ > 1.
Prédiction : les 11 hauteurs d'équilibre sont ≤ 1 (lues dans `L1/out/l1_rows.json`), donc les 11 hypothèses sont fausses,
et le total devient 315 sur 315. Échec : une hauteur > 1, ou une erreur dans l'argument trouvée par le vérificateur.

## B7 — un seul changement de signe pour h ≥ 9, jusqu'à 10⁶
Existant : N3-b : jusqu'à 10⁵, un seul changement de signe de M_L pour chacune des 11 valeurs h ≥ 9, et 311 pour h = 8.
Prédiction : jusqu'à X = 10⁶, toujours exactement 1 pour chaque h ≥ 9 ; et h = 8 dépasse 311. Échec : un h ≥ 9 avec plus
d'un changement. Estimation : tient pour h ≥ 10 ; pour h = 9, proche du seuil, je donne 70 %.
Contrôle : les comptes de N3-b à 10⁵ retrouvés par le même passage (sortie intermédiaire).

## B8 — N3-a hors échantillon : la fenêtre de hauteur 1000 à 2000
Existant : N3-a tenue sur t ≤ 1000 (Spearman −0,9876). La fenêtre suivante n'a pas servi.
Prédiction : sur 1000 < t ≤ 2000, même protocole (balayage Rust pas 0,01, zéro le plus à droite certifié en Arb pour les
18 valeurs de h), Spearman(h, partie réelle) ≤ −0,8. Échec : > −0,8, ou moins de 18 certificats.
Estimation : tient, vers −0,95. Contrôles : avant le balayage, Rust contre Arb en 4 points de hauteur 1200 à 1999 (écart
absolu < 10⁻⁹ (1 + |G|)) ; le zéro de F21 pour h = 2, 12,436035 + 1083,4179 i, doit être retrouvé.
Limite connue d'avance : complétude en flottant ; ce ne sont pas des bornes.
