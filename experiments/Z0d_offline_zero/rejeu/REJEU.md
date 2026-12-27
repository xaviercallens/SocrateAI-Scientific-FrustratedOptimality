# Z0-d — rejeu dans le dépôt (Claude Code, rejoueur, 26 déc. 2026)

Rédigé avec l'assistance d'une IA. Rôle : rejouer, pas corriger les verdicts. Aucun palier. V2 (agy) due.

## Rejeu de `z0d.py`
python-flint 0.9.0, un cœur : `RESULT_Z0d.json` **identique octet pour octet** au fichier fourni (536 feuilles).
Durée : 17 min de calcul contre « 4 minutes » annoncées.

## Critère d'enroulement : relecture
Lu dans `z0d.py`. Chaque côté du carré est découpé en segments ; chaque segment est couvert par une boule Arb ; le
certificat exige que l'image de chaque boule exclue 0 avec rayon < 0,5 |centre| et que les boules voisines partagent
une extrémité. Sous ces conditions l'argument varie de moins de 60° par segment et la somme des variations est le
nombre de tours exact. **Je trouve le critère correct.** Sa faiblesse est pratique : un découpage fixe (800 segments)
échoue là où la fonction passe près de 0 sur le bord, d'où les 5 « non certifiés ».

## « Le remplacer par l'outil du dépôt » : il n'y a pas d'outil générique
Les certificats du dépôt (par exemple `experiments/F8_decisive/A1_hecke/certify_zeros.py`) sont écrits fonction par
fonction. J'ai donc réécrit le même principe pour cette fonction, **sans reprendre `z0d.py`** : `z0d_recert.py`
(caractères reconstruits à partir du symbole de Kronecker, enveloppe Arb par segment, subdivision adaptative jusqu'à
la profondeur 14, extrémités évaluées exactement). Limite : même producteur de famille (Claude) et même bibliothèque
(Arb) ; ce n'est pas la vérification V2.

## Résultat (`recert_h0.005.txt`, copié du fichier de sortie)
- Témoins : 2ζL autour du premier zéro de ζ : 1 tour (attendu 1) ; carré décalé : 0 ; Z_{Q₁} au même endroit : 0
  (attendu 0, c'est un zéro de l'autre terme seulement) — PASS.
- **35 certifiés sur 35**, carré de demi-côté 1/200, enroulement 1 ; carré décalé de 0,02 : 0 pour les 35.
- **Les 30 certificats du lot tiennent.**
- **Les 5 candidats non certifiés du lot sont certifiés ici** (même carré, subdivision adaptative) :
  0,634907602 + 46,758408657 i ; 0,591212622 + 103,794593422 i ; 0,673659721 + 135,008818964 i ;
  0,591563107 + 151,908219119 i ; 0,556230871 + 159,797577810 i.

Le verdict Z0-d1 du lot (« tenue », 30 certifiés) n'est pas modifié ; ceci est un complément. La réserve du lot reste
entière : la grille trouve des zéros, elle ne les compte pas ; ne pas écrire « 35 zéros hors droite pour t ≤ 200 ».
