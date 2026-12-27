# PREREG L6 — une loi pour la rareté des zéros à droite du zéro réel (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Figé avant tout calcul du modèle. Aucun palier posé.
Demande de Xav : rendre quantitative la rareté observée en L4 (nombre de zéros de Z_h à droite de son zéro réel, en
fonction de la hauteur h).

## Existant (cherché le 27 déc., voir aussi `../L4_high_h/PREREG.md`)
Pour ζ, Borchsenius–Jessen (1948) : le nombre de solutions de ζ(s) = a à droite d'une abscisse croît comme c·T, et c
se lit sur la loi limite de log ζ sous le modèle des phases aléatoires (Bohr–Jessen). Pour les fonctions d'Epstein
binaires : Lee (2014), Lamzouri (2021). La méthode est donc classique ; son application à nos séries n'a pas été
trouvée. **Tour heuristique (palier X) : aucun théorème n'est revendiqué.**

## Modèle
G(s) = ζ(s) ζ(s−11)/L(Δ, s) est un produit eulérien. On remplace p^(−it) par des phases X_p indépendantes et uniformes.
Avec Λ = log G (somme de termes indépendants), les zéros de Z_h sont les points où Λ = log|w_h| + iπ(2k+1).
Formule de Kac–Rice : nombre moyen de zéros par unité de t et de σ = Σ_k E[ |Λ'|² δ(Λ − z_k) ], calculé par inversion de
Fourier de la fonction caractéristique jointe (produit sur les premiers : quadrature exacte pour p ≤ 2000, cumulants
d'ordre 4 au-delà). Densité à droite de σ₀ : c(h) = intégrale en σ de σ₀ à 11,99.
**Hauteur finie** : on ne garde que les premiers p ≤ P. Hypothèse de travail figée : **P = t** (hauteur du milieu de la
fenêtre, en moyenne géométrique). La loi limite est P = ∞.

## Données déjà vues (à reproduire, pas à prédire) — candidats du balayage L4 sur la droite σ_réel(h) + 0,002
h = 10 : 110 sur ]2·10³ ; 2·10⁴], 7 125 sur ]2·10⁴ ; 4·10⁵], 14 918 sur ]4·10⁵ ; 10⁶]. h = 12 : 0 ; 8 ; 35. h = 13 : 0 ; 0 ; 1.
h ≥ 14 : 0 jusqu'à 10⁶ ; les deux premières tranches du balayage de nuit (10⁶ à 2·10⁶) ne montrent rien non plus ;
**les tranches suivantes n'ont pas été lues.**

## Prédictions figées
- **L6-a (ajustement, sans paramètre libre)** : avec P = t, le modèle donne pour h = 10 les trois comptes à un facteur 2
  près, et pour h = 12 le total 43 à un facteur 3 près. Échec sinon ; dans ce cas on rapporte quel P les aurait donnés,
  **comme constat, sans remplacer la prédiction**.
- **L6-b (hors échantillon)** : le modèle est ensuite évalué pour h = 14, 16, 18, 22, 25, 30, 46 sur ]10⁶ ; 10⁷] ; les
  nombres attendus sont écrits dans `out/` et committés **avant** la lecture du balayage de nuit. Critère : le nombre
  observé pour h = 14 est dans l'intervalle de Poisson à 95 % du nombre attendu.
- Estimation avant calcul : L6-a incertaine (une chance sur deux) : la règle P = t est une supposition.

## Contrôles
- K1 : la densité de Λ donnée par l'inversion de Fourier contre un tirage Monte-Carlo direct (10⁶ tirages, σ = 11,52) :
  probabilité de trois rectangles, écart relatif < 5 %.
- K2 : normalisation (intégrale de la densité = 1 à 10⁻⁶) et positivité aux points utilisés.
- K3 : stabilité en doublant la grille de Fourier et la quadrature (écart relatif < 1 % sur c(10)).
- K4 mutant : sans le facteur |Λ'|² (remplacé par 1), le compte de h = 10 doit sortir de la fenêtre « facteur 2 ».
