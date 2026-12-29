# L6c — résultat (29 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). Palier X (flottant) proposé ; aucun palier posé. Nombres copiés de
`out/l6c.txt` (produit par `python3 -I l6c_post.py`, rc 0). PREREG gelé : étiquette `prereg/L6c`.

## Comptes de W5 = ]10⁷ ; 3·10⁷] (pas 0,04 ; 40 tranches)

| h | attendu (P = 10⁷) | observé (tours perdus arrondis) | r = attendu / observé | plus grand écart à l'entier par tranche |
|---|---|---|---|---|
| 10 | 677 477 | 744 192 | 0,9104 | 0,4767 |
| 12 | 4 718,8 | 3 157 | 1,4947 | 0,2286 |
| 13 | 301,5 | 100 | 3,0150 | 0,1791 |
| 14 | 14,02 | 0 | — | 0,1491 |
| 16 à 46 | — | 0 | — | ≤ 0,1132 |

## Verdicts des paris figés

- **L6c-a (h = 12) : TENUE** (3 157 dans [2 527 ; 4 718]).
- **L6c-b (h = 13) : TENUE** (100 dans [53 ; 301]).
- **L6c-c (h = 14) : MANQUÉE** — aucun tour perdu pour h = 14 dans W5 (somme −0,0099 sur 40 tranches ; aucun événement).
- **L6c-d (h = 10) : TENUE à la lettre** (744 192 dans [698 430 ; 797 031]) — **mais voir K-a** : ce compte est biaisé vers le bas.
- **L6c-e : TENUE** (aucun tour perdu pour h ≥ 16).

## Contrôles

- K-d : **PASS** (40 tranches contiguës de 10⁷ à 3·10⁷, chacune terminée par `END h=46`).
- K-c : **PASS** (h = 46 : somme −0,0128, arrondie 0).
- K-b : **PASS** (la tranche ]9,5·10⁶ ; 10⁷] refaite donne les 10 lignes END du fichier de nuit, identiques).
- K-a : **FAIL.** Sur ]10⁷ ; 1,05·10⁷], le pas 0,02 donne 72 tours perdus pour h = 12 contre 69 au pas 0,04 (−71,9297 contre
  −68,9297) ; h = 13, 14, 16 identiques. Lu ensuite dans le même fichier (h = 10 n'était pas dans le contrôle) : 18 390
  contre 17 432 pour h = 10, et le pas 0,02 garde lui-même 3 931 « grands pas » (variation d'argument > 2,5 rad entre deux
  points) contre 7 449 au pas 0,04. **Le pas 0,04 perd des tours pour h = 10 et h = 12** (sur cette tranche : 5,2 % et
  4,2 %), et le pas 0,02 n'est pas encore convergé pour h = 10. Pour h = 13, 14 et au-delà, aucun grand pas : comptes
  non touchés.

## Lecture

- **h = 14 : aucun zéro trouvé à droite du zéro réel jusqu'à 3·10⁷** (flottant, droite σ_14 = 11,677182561, pas 0,04, sans
  grand pas). La question « h ≥ 14 » reste non tranchée, avec une fenêtre trois fois plus haute qu'au balayage de nuit.
  L'attendu du modèle (14,02 avec P = 10⁷) est contredit : 0 observé quand 14 étaient attendus. Même en divisant l'attendu
  par le rapport de h = 13 (3,02), on attendait 4,6 zéros ; en voir 0 a une probabilité d'environ 1 % sous Poisson.
  **Le modèle surestime d'autant plus que l'événement est rare**, et plus fortement pour h = 14 que pour h = 13.
- **La tendance lue après coup en L6c (PREREG) se confirme pour h = 12 et 13 :** r décroît quand la fenêtre monte —
  h = 12 : 8,88 → 3,67 → 1,868 → 1,495 ; h = 13 : 8,46 → 5,78 → 3,02. Avec le biais de K-a, r pour h = 12 serait vers 1,43.
- **Conséquence pour L4 et L6 :** le balayage de nuit de L4 (10⁶ à 10⁷) et le W4 de L6 utilisent le même pas 0,04 : leurs
  comptes pour h = 10 et h = 12 sont probablement biaisés vers le bas de quelques pour cent (non mesuré sur ces fenêtres).
  Les conclusions sur h ≥ 13 ne sont pas touchées (aucun grand pas). À écrire en addendum dans L4 et L6 avant tout usage des
  comptes de h = 10 et 12.
- Littérature (`../L6_rarity_law/LITERATURE.md`) : la convergence lente du compte vers le modèle est connue en ordre de
  grandeur (erreur en puissance de 1/log T) ; la surestimation croissante pour les événements rares n'y a pas été vue.

## Limites

Flottant ; tours perdus, pas zéros certifiés. Le compte de h = 10 n'est pas fiable au pas 0,04. Vérification par une autre
famille de modèles : due.
