# P-C, étage 1A : borne haute certifiée de σ*(NaCl) par des boîtes — pré-enregistrement (29–30 déc. 2026)

Producteur : Claude (XAVGAMSRV). Proposé dans `RESULT_PC0.md` §7, lancé après le « Continue » de Xav (29 déc., 23 h 02), que le
coordinateur a transmis comme accord pour l'étage 1A. Tag `prereg/SIGMA-PC-1A`, posé avant le calcul de toute bande revendiquée.
Aucun palier n'est posé ici.

## 1. Existant et estimation standard (faits avant gel)

- Pince : 1,855 ≤ σ*(NaCl) ≤ 2,24 (PB2 palier B ; F33). Zéros flottants jusqu'à 1,9344 (étage 0, palier X).
- F33 a certifié NaCl avec la troncature « n ≤ M » (M = 30). F42 a introduit la troncature **lisse** (somme principale sur tous
  les n ≤ N à facteurs premiers ≤ M) et la borne d'ordre 2, mais ne l'a appliquée qu'à CsCl et ZnS, jamais à NaCl.
- Estimation standard (`pc1_estimate.py`, flottant, min sur le tore par L-BFGS, 60 départs) : la marge
  min|Z_S| − (reste non lisse + queue) devient négative vers σ ≈ 2,05–2,06 pour M = 13, N = 20 000, avant le terme de bande E.
  **La série réduite G de l'étage 0 n'aide pas ici** : ses marges sont égales ou un peu moindres que celles de Z (M = 30 :
  1,656 contre 1,742 à σ = 2,24). On certifie donc Z directement, avec un vérificateur déjà audité.
- Exploration du proposeur Rust (f64, non fiable, avant gel, hors vérificateur) : M = 13, N = 20 000, pad 0,07 : arbre complet à
  σ = 2,195 (14 843 nœuds), 2,105 (169 527), 2,075 (696 219, 107 s).
- Essai à blanc complet sur la bande [2,250 ; 2,260] (hors revendication, déjà sans zéro par F33) : `E1A/dry_run_output.txt`.
  Certifiée (2 888 feuilles, borne la plus basse 0,0011) ; contrôles PI, C0, C1, C2, C3 (zéro planté non certifié), C4 (feuille
  retirée détectée), C5, C6 verts ; **porte des mutants 9/9**. Vérificateur : 2 à 3 ms par feuille.

## 2. Énoncé (par bande)

Celui de F42 (`experiments/F42_smooth_torus/PREREG.md`, « Claim »), pour les coefficients a(n) = Σ_{x²+y²+z²=n} (−1)^{x+y+z}.
Vérificateur `E1A/check_cert_1a.py` : copie de `F42/E1/check_cert42.py`, seule la matière « nacl » est ajoutée (diff : 7 lignes).
Porte des mutants `E1A/mutants_1a.py` (copie de celle de F42, bande à blanc [2,250 ; 2,260]).

## 3. Plan figé

- M = 13, N = 20 000, plafond 20 000 000 nœuds par bande, `smooth o2`.
- Bandes de largeur 0,01 de [2,23 ; 2,24] à [2,10 ; 2,11] (14 bandes), puis de largeur 0,005 de [2,095 ; 2,100] à [2,050 ; 2,055]
  (10 bandes). Recherche au milieu de chaque bande.
- Pad de la recherche (règle figée, leçon de F42) : `E1A/pad_for.py s1 s2` = (reste non lisse + queue à s1 + E) − (reste non lisse
  + queue au milieu) + 0,01, calculé en flottant. Le pad ne touche que le proposeur ; le vérificateur recalcule tout.
- Toutes les bandes sont calculées (5 en parallèle, priorité BelowNormal). Le demi-plan certifié est le plus bas s atteint
  **sans trou** depuis 2,24. Une bande ratée est écrite ratée ; pas de relance avec d'autres paramètres sans addendum daté.
- Plafond de coût : 30 h-cœur.

## 4. Prédictions (probabilités subjectives)

- U1 : toutes les bandes de [2,10 ; 2,24] sont certifiées, donc **σ*(NaCl) ≤ 2,10**. 80 %.
- U2 : le demi-plan descend à 2,08 ou plus bas. 55 %.
- U3 : il descend à 2,06 ou plus bas. 25 %.
- U4 : aucune bande sous 2,05 n'est tentée ; le dernier gain vient d'une petite marge (borne la plus basse < 0,01) : non noté.

## 5. Bras faux et contrôles

- **Bras faux intégré (doit échouer)** : la bande [1,850 ; 1,860] contient le zéro certifié de PB2 (σ₀ = 1,855). Le proposeur
  (plafond 2 000 000 nœuds, pad calculé par la règle) ne doit pas fournir d'arbre complet ; s'il en fournit un, le vérificateur
  doit le refuser. Une certification de cette bande serait un bug, et annulerait tout l'étage.
- Sur la bande la plus haute ([2,23 ; 2,24]) : C3 `--plant`, C4 `drop_leaf`, C5–C6 `--sound`, comme F42.
- Porte des mutants rejouée avant les bandes ; si elle échoue, aucune bande n'est calculée.
- Chaque verdict archive le SHA-256 du certificat, la ligne de recherche et la sortie du vérificateur (`E1A/verdicts/`). Les
  certificats restent hors git (taille), régénérables par la commande déterministe.

## 6. Vérification croisée

agy (autre famille) : relire le diff du vérificateur, rejouer le vérificateur sur deux certificats régénérés (la bande la plus
basse certifiée et une autre), refaire la règle de pad, et chercher un défaut d'énoncé. Producteur ≠ vérificateur.
