# Marge m_a (troisième addendum de WENG6) — résultat, 26 décembre 2026

Rédigé avec l'assistance d'une IA (Claude Code, producteur). Observable exploratoire, palier R ; **aucune prédiction
n'était figée, aucun verdict de WENG6 n'est modifié**. Arithmétique de boules à 300 bits ; les quadratures ne sont pas
bornées (comme dans WENG6). Aucun palier posé. Décomposition et contrôles : `CHOIX.md`, écrit avant le calcul.

## Contrôles : tous passent (`out/controls.txt`)
- C1 : évaluateur contre une somme directe sur le réseau en s = 6 + 3i : écarts relatifs 7,2e-11 et 4,7e-11.
- C2 : près de s = 3/2, |F_a| ≈ 6e5 et |D_a| ≈ 0,5 pour les quatre valeurs de a : le pôle est annulé par le terme de plan.
- C3 : mutant (facteur 2 oublié) : |D| ≈ 3e5, le pôle n'est plus annulé.
- C4 : sur la droite critique, concordance avec `f_line` de WENG6 à mieux que 1e-62.

## Relevé (`out/marge_summary.txt`, copié du fichier) : s = 0,80 + i t, t de 1 à 320, pas 0,05
| a | part des points où m_a < 1 | médiane de m_a par fenêtre [1;20] [20;40] [40;80] [80;160] [160;320] |
|---|---|---|
| 2^(−1/2) | 0 % partout | 438 ; 400 ; 496 ; 543 ; 712 |
| 0,74 | 0 % partout | 534 ; 405 ; 580 ; 579 ; 771 |
| 0,77 | 0 % partout | 541 ; 426 ; 591 ; 620 ; 779 |
| 0,80 | 0 % partout | 508 ; 415 ; 595 ; 668 ; 813 |
- Le dénominateur |h_a(s)| − |h_a(3/2 − s̄)| est négatif ou nul en 54 à 100 points de la première fenêtre (bas de la
  fenêtre, t < 5 environ) et positif partout ensuite ; rapporté à |h_a(s)| il vaut en médiane 0,10 puis 0,20 à 0,35.
- Le reste domine : |D_a| / |h_a(s)| vaut en médiane 40 à 48 sur [1;20] et 250 à 265 sur [160;320], pour les quatre a.

## Lecture
1. **Avec ce choix de décomposition, la marge ne sépare rien.** m_a est de plusieurs centaines pour toutes les valeurs de
   a et à toutes les hauteurs, y compris là où WENG6 trouve tous les zéros sur la droite (a = 2^(−1/2), T ≤ 80). Elle ne
   passe pas « de moins de 1 à plus de 1 » : elle n'est jamais sous 1. Les deux lectures prévues par l'addendum
   (« compatible avec une bande », « compatible avec la fonte ») supposent une marge qui franchit 1 ; aucune ne s'applique.
2. **Le mécanisme du rang 2 n'a pas d'analogue ici sous cette forme** : les termes de rang 1 (chaîne et son dual) sont
   40 à 250 fois plus petits que le reste, alors qu'en rang 2 les deux termes constants portent l'argument. Cela rejoint
   `../LITTERATURE_LS.md`.
3. m_a croît lentement avec la hauteur (facteur 1,4 à 1,9 entre la deuxième et la dernière fenêtre). C'est une
   observation ; elle ne dit rien de la fonte, puisque m_a est déjà très au-dessus de 1 là où il n'y a pas de fonte.

## Limites
- Décomposition non canonique : le terme de rang 2 (zêta d'Epstein du plan et son partenaire) est resté dans D_a. Il est
  plausible qu'il en soit la plus grande part ; **non calculé, non testé**. Un autre choix donnerait une autre marge.
- Une seule abscisse (0,80), quatre valeurs de a ; pas de second réglage de quadrature pour ce relevé (C1 et C4 seuls).
- La forme exacte de l'argument de Lagarias–Suzuki n'a pas été relue ligne à ligne.

## Fichiers
`marge.py`, `CHOIX.md`, `out/controls.txt`, `out/marge_log.txt`, `out/marge_summary.txt`, `out/marge_series.json`.

**Demande de vérification.** Relire `CHOIX.md` (la formule de h_a, le terme dual), rejouer `marge.py`, recalculer D_a
en trois points avec un autre code, et dire si un choix incluant les termes du plan mérite un tour.
