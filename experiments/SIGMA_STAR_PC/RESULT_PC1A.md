# P-C, étage 1A : borne haute certifiée de σ*(NaCl) — résultat (30 déc. 2026)

Producteur : Claude (XAVGAMSRV). Pré-enregistrement `PREREG_PC1A.md` (tag `prereg/SIGMA-PC-1A`). **Palier B posé par Xav le 30 déc. 2026** (LL-56), sous la dépendance
déclarée à F33 (§1). (Ligne ajoutée après le verdict ; le reste du fichier est inchangé.) **V2 agy (VR-31) : accept_with_notes** (`V2_agy_1A/REPORT.md`), notes traitées au §5. `paper/` non touché.

## 1. Résultat

**Z_NaCl(s) n'a aucun zéro dans la bande 2,065 ≤ Re s ≤ 2,24** : 21 bandes contiguës, certifiées en Arb par le vérificateur F42
(troncature lisse M = 13, N = 20 000, bornes d'ordre 1 et 2), sans trou. Avec F33 ([2,24 ; 2,29]) et la dominance F32 (au-delà
de 2,29), cela donne le demi-plan **Re s ≥ 2,065**, donc **σ*(NaCl) ≤ 2,065** (contre 2,24 avant).

La pince de NaCl passe de [1,855 ; 2,24] à **[1,855 ; 2,065]** : sa largeur est divisée par 1,9. Les zéros flottants de l'étage 0
(jusqu'à 1,934) sont dans la pince, à 0,13 sous la nouvelle borne haute.

**Dépendance déclarée [VR-31 D4].** Le demi-plan s'appuie sur F33 pour [2,24 ; 2,29] : partition exacte re-vérifiée (LL-33),
mais la vérification croisée des feuilles de F33 est toujours due. Sans F33, ce qui est certifié ici est la bande [2,065 ; 2,24].

| bande | largeur | feuilles | borne la plus basse (Arb, 96 bits) | revue par agy |
|---|---|---|---|---|
| [2,23 ; 2,24] | 0,01 | 3 952 | 1,379·10⁻³ | oui (feuilles refaites) |
| [2,15 ; 2,16] | 0,01 | 20 570 | 5,726·10⁻⁶ (la plus serrée) | oui |
| [2,10 ; 2,11] | 0,01 | 90 092 | 3,40·10⁻⁵ | relevé seulement |
| [2,070 ; 2,075] | 0,005 | 386 056 | 1,923·10⁻⁵ | oui |
| [2,065 ; 2,070] | 0,005 | 655 422 | 3,878·10⁻⁵ | oui (suivi D5) |
| [2,060 ; 2,065], [2,055 ; 2,060], [2,050 ; 2,055] | 0,005 | — | proposeur non décidé (20 millions de nœuds) | — |

Toutes les bandes et sorties : `E1A/verdicts/` (SHA-256 de chaque certificat, ligne de recherche, sortie du vérificateur).
Sur les bandes non décidées, le minimum trouvé de |Z_S| au centre des boîtes (1,3758 ; 1,4108 ; 1,4452) est à peine sous la marge
(1,3761 ; 1,4112 ; 1,4476) : **la méthode, avec M = 13, atteint là sa limite**, ce n'est pas l'indice d'un zéro.

## 2. Notes des prédictions figées

| prédiction | énoncé | issue |
|---|---|---|
| U1 | [2,10 ; 2,24] certifiée, σ* ≤ 2,10 (80 %) | **tenue** |
| U2 | demi-plan à 2,08 ou plus bas (55 %) | **tenue** (2,065) |
| U3 | demi-plan à 2,06 ou plus bas (25 %) | **perdue** : [2,060 ; 2,065] non décidée |
| U4 | non noté | — |

L'estimation standard (marge nulle vers 2,05–2,06 avant le terme de bande) était juste à 0,01 près.

## 3. Ce que l'étage 1A dit de la piste P-C

- **La série réduite G de l'étage 0 n'a servi à rien pour la borne haute** : ses marges sont égales ou un peu moindres que celles de
  Z (estimation de §1 du pré-enregistrement). Le gain vient de la troncature lisse de F42, jamais appliquée à NaCl.
- La pince [1,855 ; 2,065] laisse 0,13 entre la nouvelle borne haute et les zéros flottants (1,934). Avec M = 13, la méthode ne peut
  pas descendre plus bas ; il faudrait M plus grand (plus de dimensions, beaucoup plus de boîtes) ou une autre idée.

## 4. Contrôles

- Essai à blanc [2,250 ; 2,260] (hors revendication) : certifié ; PI, C0–C6 verts.
- Bande du haut [2,23 ; 2,24] : C3 (zéro planté) non certifié, C4 (feuille retirée) détecté, C5–C6 (`--sound`) verts.
- **Porte des mutants : vide pendant le calcul, corrigée après** [VR-31 D1, D2]. Voir §5.
- Bras faux [1,850 ; 1,860] : le proposeur n'a pas fourni d'arbre (2 000 000 nœuds). **C'est un test faible** [D3] : le vérificateur
  n'a pas été appelé, et la marge de troncature (4,56) y écrase |Z_S| sur un quart du tore ; la bande échouerait même sans zéro.
  agy a vérifié que le vérificateur refuse la bande avec un arbre valide (borne −13,8).

## 5. V2 agy (VR-31) : accept_with_notes

agy (Gemini, autre famille) a écrit son propre vérificateur (aucun import du mien, 128 bits, contrôle croisé en décimal à
55 chiffres) et refait **trois certificats complets** : [2,070 ; 2,075] (386 056 feuilles), [2,150 ; 2,160] et [2,230 ; 2,240] ;
mêmes bornes que les miennes à toutes les décimales publiées ; puis [2,065 ; 2,070] (suivi D5). Il a vérifié la continuité des 20 bandes de [2,070 ; 2,24], les
SHA-256, les coefficients de NaCl (deux énumérations exactes, 0 écart), la règle de pad, et que rien dans l'argument de F42 n'est
propre à CsCl ou ZnS. Notes :
- **D1 (majeur) : la porte des mutants était vide.** Le dossier des mutants était un niveau trop bas : chaque mutant plantait à
  l'import (`prereg_guard` introuvable), et la porte comptait un plantage comme une détection. L'essai à blanc et le calcul ont
  donc affiché « 9/9 » sans exécuter un seul mutant. **Corrigé après le calcul, écrit ici, l'ancienne sortie gardée telle quelle**
  (`E1A/dry_run_output.txt`) : dossier remis au bon niveau, un plantage n'est plus une détection. Porte rejouée
  (`E1A/mutants_a1_output.txt`) : **9/9 vraiment détectés**, chacun par un contrôle nommé (C5, C6, C2, C1). agy avait obtenu la même
  chose de son côté. Le vérificateur n'a pas changé ; les verdicts tiennent.
- D2 (moyen) : le test T2 ne vérifiait pas que c'était C1 qui rejetait la partition fausse. Corrigé ; `partition_bypassed` est
  détecté par T2 sous la forme corrigée.
- D3 (moyen) : bras faux faible. Dit au §4.
- D4 (moyen) : le demi-plan dépend de F33, dont la V2 est due. Dit au §1.
- D5 (mineur) : la bande [2,065 ; 2,070] n'était pas finie au moment de la V2. **Fait ensuite** (« Follow-up D5 » du rapport) :
  agy l'a refaite en entier avec son vérificateur (655 422 feuilles) : certifiée, borne 3,87828·10⁻⁵, identique à la mienne. Les
  quatre certificats refaits par agy couvrent donc la bande la plus basse, la plus serrée et la plus haute.
- D6 (mineur) : « diff : 7 lignes » (c'est +7/−4) ; docstring qui cite encore `check_cert42.py` ; bornes arrondies dans le texte.

## 6. Écarts déclarés

- Porte des mutants vide pendant le calcul (D1), corrigée après : ce n'est pas une relance, les bandes n'ont pas été recalculées.
- Proposeur Rust compilé ici avec la chaîne GNU (l'éditeur de liens MSVC manque sur XAVGAMSRV) ; il n'est pas dans la base de
  confiance.
- Coût : environ 8 h-cœur au plus (5 processus de 23 h 13 à 0 h 56, plus les contrôles) ; plafond 30.

## 7. Suite possible

- Vérification croisée des feuilles de F33 ([2,24 ; 2,29]), pour que le demi-plan ne dépende que de résultats revus.
- Descendre sous 2,065 : M = 17 ou 19 (estimation : marge positive jusque vers 2,04), au prix de beaucoup plus de boîtes.
- Monter la borne basse au-dessus de 1,855 : certifier un des zéros flottants de l'étage 0 (étage 1B).
