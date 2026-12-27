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
