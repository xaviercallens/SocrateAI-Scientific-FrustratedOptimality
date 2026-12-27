# RESULT L3 — une infinité de changements de signe pour h = 2 à 9 (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Pré-enregistrement : `PREREG.md` (étiquette `prereg/L3`),
figé avant le calcul. Un seul passage. Sortie : `out/landau.txt` (tous les nombres ci-dessous en sont copiés).
**Non vérifié par une autre famille pour la partie certificat ; l'idée vient du vérificateur de L2 (agy), ce tour en est
la contre-vérification.** Aucun palier posé. Rien n'est présenté comme nouveau avant une recherche de littérature.

## Verdicts
- **L3-a : TENUE.** Pour h = 2, 3, 4, 5, 6, 7, 8, 9, Z_h n'a aucun zéro réel à droite du meilleur zéro complexe certifié
  (boîtes certifiées négatives : 0 ; 56 ; 249 ; 231 ; 231 ; 235 ; 240 ; 247 ; aucune non décidée). Par l'argument du
  PREREG (Landau), la somme M_L change donc de signe une infinité de fois pour ces huit hauteurs.
- **L3-b : TENUE.** Pour les dix hauteurs h ≥ 10, le zéro réel est à droite de tous les zéros complexes certifiés :
  l'argument ne conclut pas.

| h | zéro complexe utilisé (partie réelle) | zéro réel dans ]11 ; 12[ | conclusion |
|---|---|---|---|
| 2 | 12,440224910 | aucun trouvé | infinité |
| 3 | 11,888119428 | aucun trouvé | infinité |
| 4 | 11,503809467 | aucun trouvé | infinité |
| 5 | 11,538070288 | aucun trouvé | infinité |
| 6 | 11,538648301 | 11,013930921 | infinité |
| 7 | 11,531631224 | 11,220020665 | infinité |
| 8 | 11,520353684 | 11,352356682 | infinité |
| 9 | 11,507378269 | 11,445335562 | infinité |
| 10 | 11,493889228 | 11,514527294 | ne conclut pas |
| 46 | 11,236554703 | 11,910309489 | ne conclut pas |
(les huit autres h ≥ 10 sont dans la sortie ; le zéro réel croît avec h, le zéro complexe décroît.)

## Ce que cela dit
- Le cas h = 9 est le plus parlant : un seul changement de signe jusqu'à 10⁶ (pari B7), et pourtant une infinité.
  L'écart entre les deux zéros n'est que 0,062 ; le premier changement suivant peut être très loin. **Sa position n'est
  pas calculée ici.**
- Le croisement se fait entre h = 9 et h = 10 : c'est là que le zéro réel passe à droite des zéros complexes connus.
  Pour h ≥ 10, « M_L garde son signe pour toujours » reste **ouvert** : il faudrait prouver qu'aucun zéro complexe
  n'est à droite du zéro réel, à toute hauteur. On ne le sait que pour t ≤ 2000 (balayage flottant, palier X).

## Contrôles (tous passent)
C1 évaluateur réel contre `n3_arb.py` (3 points, 9 chiffres) ; C2 zéros réels du vérificateur retrouvés à 10⁻⁸
(h = 8, 9, 10) ; C3 mutant : zéro complexe fictif à gauche du zéro réel → 1 494 boîtes non décidées, le certificat
échoue comme il doit ; C4 coefficients positifs jusqu'à 4 000 pour les 18 hauteurs.

## Limites
- L'argument est une preuve à la main (palier C proposé) appuyée sur des boîtes certifiées (B proposé) et sur les zéros
  complexes certifiés par N3 et B8. L'outil `n3_arb.py` a un défaut latent relevé par agy (voir L2) ; agy a recertifié
  par sa propre méthode les zéros de h = 2, 4, 5, mais pas ceux de h = 3, 6, 7, 8, 9. **À refaire avec un outil corrigé.**
- « Aucun zéro réel trouvé » pour h = 2 à 5 veut dire : pas de changement de signe entre 11 et 12 − 10⁻³ ; seul
  l'intervalle à droite du zéro complexe est certifié.
- Points 1, 2 et 4 du PREREG (formule intégrale, Landau, positivité des coefficients, voisinage du pôle) : à relire.
- Littérature non cherchée : l'argument est classique pour la fonction de Mertens ; son usage pour ces séries est
  peut-être connu.

## Demande de vérification
Relire l'argument ; recertifier les zéros complexes de h = 3, 6, 7, 8, 9 avec un outil indépendant ; refaire les boîtes.

## Corrections après vérification croisée (27 déc. 2026)
Vérificateur : agy (famille Gemini) ; rapport dans `verify_agy/REPORT.md` (chemins de machine remplacés par des marqueurs,
rien d'autre changé ; il couvre aussi un travail d'un autre dépôt). Verdicts : L3-a et L3-b **acceptés avec corrections** ;
addendum 3 de L1 et `b4_exact.py` **acceptés** (les 315 classements refaits). Le texte ci-dessus est laissé tel qu'écrit.
Ce qu'agy a fait de plus : il a recertifié les huit zéros complexes de h = 2 à 9 directement sur Z_h, sans `n3_arb.py`
(la limite signalée plus haut est donc levée pour L3-a) ; il a certifié que Z_h n'a aucun zéro réel sur [11 ; ∞[ pour
h = 2 à 5, et un seul dans ]11 ; 12[ pour h ≥ 6.
1. Compléments à l'argument du PREREG (non modifié) : (i) L(Δ, s) ne s'annule pas pour Re s ≥ 11 (écart à 1 inférieur à
   0,02), donc un zéro de G − w_h est bien un zéro de Z_h ; (ii) |L(Δ, σ)| < 1,08 près de 12 vient de la borne de Deligne ;
   (iii) le pôle en s = 0 du facteur 1/s ne gêne pas, l'abscisse étant > 11 ; (iv) Landau s'applique dès que le signe est
   constant au sens large, donc les changements de signe obtenus sont stricts.
2. Contrôles trop faibles : deux mutants d'agy passaient (queue de Deligne retirée ; couverture arrêtée à 11,55), et le
   script sortait 0 même si L3-a échouait. C4 s'arrêtait à 3 999 et non 4 000. Version 2 de `landau.py` : C4 corrigé,
   C5 (queue contre un vrai reste) et C6 (couverture complète) ajoutés, code de sortie lié aux verdicts ;
   `out/landau_v2.txt` : tous les contrôles passent, table identique à la première.
3. Formulations : « le zéro complexe décroît » n'est vrai que pour h ≥ 6 ; lire partout « zéros complexes certifiés
   **du dépôt** » ; les 18 zéros utilisés viennent tous du balayage 1000 < t ≤ 2000.
4. Avis d'agy sur la nouveauté : le théorème de Landau et son usage pour les fonctions sommatoires sont classiques ;
   le seuil h ≤ 9 pour ces séries est un calcul propre à ce dépôt, sans prétention de nouveauté.
Non prouvé (rappel d'agy) : rien pour h ≥ 10 à l'infini ; la position du changement de signe suivant pour h = 9 ;
la partie réelle maximale des zéros à toute hauteur.
