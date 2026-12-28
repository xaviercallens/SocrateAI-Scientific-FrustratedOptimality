# L6c — pré-enregistrement : le modèle des phases aléatoires rejoint-il les comptes quand la hauteur de la fenêtre monte ? (27 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). Aucun palier posé. Suite de L6 (`../L6_rarity_law`), dont les deux prédictions
ont été manquées. Ce tour ne refait aucun calcul du modèle : il utilise `../L6_rarity_law/out/main.json` tel quel et un
nouveau balayage flottant d'une fenêtre jamais regardée.

## Ce qui a été vu avant ce gel (tout)

- Tout `../L6_rarity_law/out/l6_forecast_before_night.txt` et la sortie de `l6_post.py ../L4_high_h/out` (verdicts L6-a et L6-b : manquées ; contrôle K2 en échec ; K3 non terminé).
- Tout `../L4_high_h/out/night_summary.txt` (18 tranches de 10⁶ à 10⁷) et les comptes de candidats de L4 sous 10⁶.
- Aucune hauteur au-dessus de 10⁷ n'a été balayée, pour aucun h.

Rapport r = (attendu par le modèle) / (observé), avec la densité c(h, P) de L6 (zéros par unité de hauteur, à droite du zéro réel, intégrée jusqu'à 11,99) :

| fenêtre | P utilisé | h = 10 | h = 12 | h = 13 | h = 14 |
|---|---|---|---|---|---|
| W1 ]2·10³ ; 2·10⁴] | 6325 | 195,2 / 110 = 1,775 | 2,28 / 0 | 0,16 / 0 | — |
| W2 ]2·10⁴ ; 4·10⁵] | 89443 | 7219,0 / 7125 = 1,013 | 71,03 / 8 = 8,88 | 4,80 / 0 | — |
| W3 ]4·10⁵ ; 10⁶] | 632456 | 15129,4 / 14918 = 1,014 | 128,42 / 35 = 3,67 | 8,46 / 1 = 8,46 | — |
| W4 ]10⁶ ; 10⁷] | 3162278 | 272659,5 / 286942 = 0,950 | 2057,0 / 1101 = 1,868 | 132,9 / 23 = 5,78 | 6,22 / 0 |

(W4 : attendu = c × 9·10⁶ avec c = 3,029550e-02 ; 2,285570e-04 ; 1,476998e-05 ; 6,912628e-07. Observé W4 = tours perdus arrondis.)

Lecture faite **après coup**, donc sans valeur de preuve : pour h = 12 et 13 le rapport baisse quand la fenêtre monte
(8,88 → 3,67 → 1,87 ; 8,46 → 5,78). Idée à tester : sur une fenêtre de hauteur T, les phases t·log p ne remplissent pas
encore le tore pour les événements rares (ceux qui demandent l'accord de beaucoup de nombres premiers), et le modèle des phases
indépendantes surestime d'autant plus que l'événement est rare ; l'écart se referme quand T grandit.
Aucun théorème n'est revendiqué ; aucune recherche de littérature n'a encore été faite sur cette vitesse de convergence (à faire avant tout texte d'article).

Faiblesse connue du modèle, écrite ici pour ne pas l'oublier : la coupure P est un choix. Pour h = 10 l'attendu varie
d'un facteur 5 entre P = 2·10³ et 10⁸ (l'abscisse est proche de la droite critique de ζ(s − 11)) ; pour h = 12 et 13 d'un
facteur 2,7. L'accord à 1 % pour h = 10 dépend donc de la convention P ≈ hauteur.

## Fenêtre nouvelle et convention

W5 = ]10⁷ ; 3·10⁷], pas 0,04, mêmes droites que le balayage de nuit de L4 (outil `../L4_high_h/rust`, inchangé).
Coupure : P = 10⁷ (déjà dans `main.json` ; la moyenne géométrique 1,73·10⁷ n'y est pas, et rien n'est recalculé).
Attendus sur 2·10⁷ de hauteur : h = 10 : 677 477 ; h = 12 : 4 718,8 ; h = 13 : 301,5 ; h = 14 : 14,02
(c = 3,387387e-02 ; 2,359401e-04 ; 1,507542e-05 ; 7,009969e-07). Observé = somme des tours perdus, arrondie.

## Prédictions figées

- **L6c-a (h = 12)** : 1,00 ≤ r(W5) < 1,868, c'est-à-dire observé entre 2 527 et 4 718 inclus.
- **L6c-b (h = 13)** : r(W5) < 5,78 et ≥ 1, c'est-à-dire observé entre 53 et 301 inclus.
- **L6c-c (h = 14)** : au moins un tour perdu dans W5. (Si le rapport valait celui de h = 13 en W4, l'attendu serait 2,4 : le risque d'en voir zéro est d'environ 9 %. Pari assumé.)
- **L6c-d (h = 10)** : 0,85 ≤ r(W5) ≤ 0,97, c'est-à-dire observé entre 698 430 et 797 031 inclus.
- **L6c-e** : aucun tour perdu pour h ≥ 16.

Chaque prédiction a son verdict séparé. Un verdict manqué reste manqué.

## Contrôles (tous exécutés, échecs consignés)

- K-a (pas) : la tranche ]10⁷ ; 1,05·10⁷] refaite au pas 0,02 donne les mêmes tours arrondis pour h = 12, 13, 14, 16.
- K-b (continuité avec la nuit) : la tranche ]9,5·10⁶ ; 10⁷] refaite donne exactement les lignes du fichier de nuit.
- K-c (témoin négatif) : h = 46, somme des tours arrondie = 0.
- K-d : chaque fichier de tranche se termine par la ligne `END h=46` ; 40 tranches.

## Limites

Flottant (palier X proposé) : des tours perdus, pas des zéros certifiés. Si L6c-c est tenue, le candidat h = 14 sera
certifié à part avec `../L4_high_h/l4.py` (nouvel addendum L4), et c'est cela qui trancherait la hauteur 14.
Durée attendue : 40 tranches d'environ 25 minutes sur deux cœurs (4 et 5), une dizaine d'heures, après le recensement L7.
Vérification par une autre famille de modèles : due.
