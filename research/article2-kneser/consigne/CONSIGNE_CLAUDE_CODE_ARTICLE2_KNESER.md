# Consigne Claude Code — second article : harmonie et frustration comme vecteurs (voisins de Kneser)

Date : 22 décembre 2026. Demandeur : Xavier Callens (SocrateAI Lab).
Dépôt : `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`. Dossier proposé : `research/article2-kneser/`.
Plan de l'article : document Claude « Plan du second article : la frustration comme vecteur ».
**Ne rien commencer avant que Xavier confirme que le premier article est soumis.** Ne pas modifier le premier article.

## 0. Règles du programme (rappel, obligatoires)
- Paliers A (noyau Lean), B (calcul exact ou certifié), L (littérature), C (conjecture), X (flottant), R (rêve). Aucune IA ne fixe ni ne promeut un palier : rapporter les faits, Xavier décide.
- Prédictions figées (sha256) **avant** le calcul ; tous les contrôles exécutés ; échecs consignés sous l'ancien texte, sans effacer ; les fichiers PREREG ne se modifient jamais (addenda datés seulement). Dire quand une relance n'est pas à l'aveugle.
- Règle N-1 : pas de nouveau nom sans nouveau théorème. Chercher l'existant d'abord.
- Boucles chaudes de plus de ~20 s en Rust ou en C, ou via PARI/GP. Valider tout évaluateur rapide contre un lent.
- Pas de poussée ni de PR : commits locaux sur une branche ; Xavier pousse.
- Déclarer l'assistance IA dans chaque fichier produit.

## 1. Étape 1 — revue de littérature (bloquante)
Lire et résumer, avec citations exactes (numéro, page) :
- G. Nebe, B. Venkov, travaux sur les formes de Siegel de poids 12 et l'opérateur des 2-voisins des réseaux de Niemeier (référence exacte à retrouver ; elle a été citée de mémoire).
- G. Chenevier, J. Lannes, arXiv:1409.7616 et le livre *Automorphic forms and even unimodular lattices* (Springer) : théorème A (dimension 16), dimension 24 (valeurs propres de T_p, vecteurs propres, paramètres d'Arthur).
- H.-G. Quebbemann, E. Rains, arXiv:math/0301308 (involutions d'Atkin–Lehner sur les réseaux).
- M. Greenberg, J. Voight, *Lattice methods for algebraic modular forms on classical groups* (2014), §5 : voisins de Kneser comme méthode de calcul ; relever ce qui vaut pour les réseaux pairs sur ℤ en p = 2.
- Formule du produit scalaire de Rallis (part non ramifiée) : la série Σ [L′ : L ∩ L′]^(−m/2) sur les réseaux L′, vue comme fonction des opérateurs de voisinage. Lecture d'appui, à titre de technique seulement : `Lib/SiegelWeil/NeighbourLattices.lean` et `Lib/SiegelWeil/UnramifiedSeries/RallisSeries.lean` du dépôt public `lsernau/grh-lean` (commit 72fead10 ; cadre hermitien sur un corps CM, q_w ≥ 4 — **ne se transpose pas tel quel** à ℤ, p = 2). Citer, ne rien en déduire pour nos réseaux sans démonstration (cf. §8).
- Recherche : décomposition de séries thêta ou de zêtas d'Epstein sur les vecteurs propres des voisins de Kneser ; lien entre voisins de Kneser et zéros de zêtas d'Epstein.
Livrable : `LITTERATURE.md`, avec un verdict par question : « déjà fait », « partiellement », « pas trouvé ». **Si la décomposition harmonie/frustration existe déjà, s'arrêter et rendre compte.**

## 2. Étape 2 — reproduction en dimension 16 (contrôle positif)
Reprendre `kneser16.gp` / `piste2.py` (archive Piste2.zip, à déposer dans `research/article2-kneser/dim16/`). Rejouer : matrice des 2-voisins (14 670, 18 225 ; 12 870, 20 025), valeurs propres 32 895 et 1 800. Écart = échec de l'environnement, à corriger avant de continuer.

## 3. Étape 3 — opérateur des 2-voisins en dimension 24
- Construire les 24 réseaux de Niemeier (Gram exactes ; Leech compris), un identifiant d'isométrie fiable (système de racines + nombre de vecteurs de norme 4 + au besoin invariants plus fins ; Leech et les autres se distinguent par leurs racines).
- Énumérer les classes singulières de L/2L (2^24 classes ; utiliser les orbites sous O(L) si possible, sinon C/PARI parallélisé, avec temps limite et sauvegardes).
- Produire la matrice 24 × 24 des nombres de 2-voisins, ses valeurs propres et vecteurs propres (exacts si possible).
- **Contrôles** : somme de chaque ligne = nombre total de 2-voisins (formule à retrouver dans la littérature) ; symétrie des masses N(L,M)/|O(M)|... (relation à vérifier) ; valeurs propres comparées aux valeurs publiées par Chenevier–Lannes / Nebe–Venkov. Toute divergence bloque la suite.
- Si le calcul exhaustif dépasse le budget (plus de ~6 h sur la machine de Xavier), s'arrêter, ne pas échantillonner en silence, et rendre compte.

## 4. Étape 4 — pré-enregistrement (avant tout calcul des composantes)
Écrire `PREREG_HV.md`, calculer son sha256, le committer **avant** l'étape 5. Contenu :
- **Décomposition.** Pour chaque réseau L, le vecteur e_L (indicatrice de sa classe) sur la base des vecteurs propres. Produit scalaire fixé ici : celui pour lequel T_2 est autoadjoint (poids 1/|O(L)|), à justifier par la littérature.
- **Harmonie** H(L) = cos² de l'angle entre e_L et la direction propre de plus grande valeur propre (moyenne de Siegel). **Frustration** F(L) = 1 − H(L), et sa répartition entre les autres directions ; f_Δ(L) = part le long de la direction liée à Δ (à identifier par la littérature, pas par le calcul).
- **Prédictions** : H1 — l'ordre par H est l'inverse de l'ordre par profondeur des zéros rebelles, A₃⁸ le plus harmonieux ; V1 — la profondeur est monotone par morceaux en f_Δ (comme H-F) ; V2 — les autres composantes n'ajoutent pas de pouvoir explicatif (critère numérique fixé ici) ; V3 — Leech maximise |f_Δ|.
- **Variante « poids de Rallis » (pré-enregistrée, secondaire).** En plus de T_2 : (i) distance d(L) = nombre minimal de pas de 2-voisin de L au réseau de plus grande harmonie H, lue sur le graphe de l'étape 3 ; prédiction D1 — d est monotone en F. (ii) opérateur R_m = Σ_k T(2^k)-type pondéré par 2^(−k·m/2), tronqué à l'ordre où la queue est < 1e-12 (borne écrite), pour m ∈ {26, 50} fixés ici ; ses directions propres doivent coïncider avec celles de T_2 (contrôle, les opérateurs commutent) ; prédiction R1 — pondérer les composantes de e_L par les valeurs propres de R_m ne change pas l'ordre des 24 réseaux par H. Si R1 échoue, le dire : l'ordre dépend alors de la pondération et H1 est à lire avec cette réserve. Aucun autre poids ne doit être essayé après coup.
- **Variante « distance à Leech » (pré-enregistrée le 23 décembre 2026, secondaire).** Littérature (palier L) : le graphe des 2-voisins des réseaux de Niemeier est dû à Borcherds, de diamètre 5, et Leech n'y est relié qu'à 24A₁ ; Chenevier–Lannes, théorème B : un réseau avec racines est p-voisin de Leech si et seulement si p ≥ h (nombre de Coxeter). Calculer d_Leech(L), distance dans ce graphe, pour les 23 réseaux avec racines, **à partir de notre matrice de l'étape 3** (et la comparer au graphe publié : tout écart arrête le tour). Prédiction D2 — corrélation de rang de Spearman entre d_Leech et h supérieure ou égale à 0,8. Prédiction D3 — le classement des 23 réseaux par profondeur de zéros (données de l'article 1, lues telles quelles) est monotone en d_Leech aux ex æquo près. D2 ne contient rien de nouveau si elle tient (elle découle sans doute du théorème B) ; D3 serait à nous. Aucune des deux ne change le verdict de H-V.
- **Tour WENG6** : appliquer `ADD_WENG6_2026-12-23.md` (témoin de Lagarias–Suzuki, relevé du bord droit, prédiction H6b) avant tout calcul. Appliquer aussi `ADD2_WENG6_2026-12-23.md` : point T = 20 (prédiction H6c), largeur w(T) à chaque hauteur, verdict « fonte / bande / gel / non tranché » selon ses définitions, et raffinement du pas à 0,0005 avant de conclure à une fonte. Revérifier d'abord le seuil géométrique √(2/3). Puis `ADD3_WENG6_2026-12-23.md` : pari « bande » de Xavier, et relevé exploratoire de la marge m_a(t), après lecture de la démonstration de Lagarias–Suzuki.
- **Trois précisions tirées de la lecture de l'exposé de W. Banks (arXiv:2612.09198), ajoutées le 23 décembre 2026 avant tout calcul.** (i) Produit scalaire : l'espace des 24 classes est muni du produit pondéré par la masse, 1/|Aut(L)| (c'est lui qui rend les opérateurs de voisinage autoadjoints) ; H = cos² se calcule avec ce produit et aucun autre ; l'écrire dans PREREG_HV. (ii) Contrôle par premier : calculer T_2 et T_3 ; leurs directions propres doivent coïncider (contrôle) et seules les valeurs propres changent ; « la taille se mesure à une seule place, la divisibilité premier par premier ». (iii) Présentation : écrire chaque réseau comme terme principal (direction de Siegel, commune à la famille) plus reste ; la frustration est le reste. Aucune de ces trois lignes n'ajoute de prédiction.
- **Données de profondeur** : celles déjà certifiées dans le dépôt (premier article, classement F21c), listées par fichier et sha256. Aucune nouvelle donnée de zéros ne doit être produite après le pré-enregistrement sans addendum.
- **Contrôles** : positif (dimension 16) ; négatif (composantes permutées au hasard, 1 000 tirages, graine fixée) ; non-vacuité.

## 5. Étape 5 — calcul et verdict
Calculer H, F, f_Δ ; appliquer les prédictions sans retouche ; écrire `RESULT_HV.json` et `VERDICT_HV.md` (prédiction par prédiction : tenue / réfutée / non concluante, avec la fenêtre). Une prédiction réfutée reste réfutée.

## 5 bis. Volet « harmonie par la moyenne » (indépendant des étapes 3 à 5)
Archive `Weng1a6.zip` (à déposer dans `research/article2-kneser/moyennes/`) : pré-enregistrements WENG1–5, addenda (dont un passage invalide
et deux prédictions réfutées), code `weng1b.py`, résultats.
1. Rejouer WENG1–3 à l'identique (mêmes comptages attendus : moyenne sur [a ; √2/a], 0 zéro hors de la droite pour a ∈ [0,65 ; 0,76] et a = 1 ;
   2 à 6 pour a = 0,5 ; 0,6 ; 0,8 ; 0,9 ; 1,1 ; réseaux isolés : zéros hors de la droite).
2. Lire Lagarias–Suzuki (arXiv:math/0412039) et dire si leur argument (intégrales de séries d'Eisenstein contre des mesures positives)
   s'applique à ces moyennes. Livrable : `moyennes/LITTERATURE_LS.md`.
3. Nouveau tour pré-enregistré (`PREREG_WENG4.md`) : fenêtre élargie à Im s ≤ 100, et balayage fin de a dans [0,55 ; 1,2] au pas 0,01.
   Prédiction à écrire par Xavier ou laissée « observation seule » ; ne pas en inventer après coup.
3 bis. **Tour décisif (priorité de ce volet).** WENG5 : jusqu'à Im s = 80, la bande sans zéro hors droite est a ∈ [0,71 ; 0,77], bord gauche
   collé au bord de la zone stable (1/√2), alors qu'elle valait [0,605 ; 0,792] jusqu'à 40. Monter à Im s = 160 puis 320 (mpmath/Arb ou Rust,
   pas de flottant double au-delà de 100), a ∈ [0,68 ; 0,80] au pas 0,002. Question figée : le bord gauche converge-t-il vers 1/√2, ou la bande
   disparaît-elle ? La prédiction de Xavier est figée dans `PREREG_WENG6.md` (convergence vers 1/√2, sha256 4c7820c4…), avec ses critères : ne pas la modifier, l'appliquer telle quelle.
4. Certification Arb (python-flint) d'au moins trois zéros de la moyenne a = 1/√2 sur la droite, et d'un zéro hors de la droite pour a = 0,5.
Interdit : présenter ce volet comme une preuve, ou comme nouveau, avant la conclusion du point 2.

## 6. Lean (facultatif, petit)
Certifier au noyau des faits finis : la matrice de dimension 16 et ses valeurs propres (polynôme caractéristique), l'identité 18 225 × 286 = 12 870 × 405. Ne rien affirmer au-delà.

### 6 bis. Protocole de contrôle Lean (repris des vérifications publiques de la preuve Lean de GRH, page d'A. Sutherland, 27 nov. 2026)
Pour tout fichier Lean livré (ici et pour la Fiche 691) :
1. `Statements.lean` : les énoncés seuls, n'important que Mathlib (ou le noyau) ; aucune définition maison dans un énoncé final.
2. `Challenge.lean` : les mêmes énoncés avec `sorry`, importé par rien ; `Main.lean` : les preuves.
3. `scripts/PrintAxioms.lean` : `#print axioms` de chaque théorème ; attendu : `propext`, `Classical.choice`, `Quot.sound` au plus. Sortie copiée dans `audit.log`.
4. Énoncé élaboré : imprimer chaque énoncé avec `set_option pp.all true` et le joindre, car le noyau vérifie le terme élaboré, pas le texte.
5. Si disponibles : `lake comparator` contre `Challenge.lean`, et un second noyau (nanoda ou con-leche) sur l'export. Sinon écrire « non fait ».
6. Reconstruction à neuf dans un dossier propre, sans réseau ; sha256 des sources et de l'export ; version de Lean et commit de Mathlib notés.
7. Phrase de portée obligatoire dans le rapport : « un contrôle réussi montre que l'énoncé formel découle des axiomes selon les noyaux utilisés ; il ne dit pas que l'énoncé exprime ce qu'on voulait ». Palier A seulement après relecture humaine de `Statements.lean`.

## 7. Livrables
`research/article2-kneser/` : `LITTERATURE.md`, `dim16/`, `dim24/` (code, matrice, sorties), `PREREG_HV.md` + sha256, `RESULT_HV.json`, `VERDICT_HV.md`, `RAPPORT.md` (versions, durées, sha256 de tous les fichiers, écarts à cette consigne). Aucune modification hors de ce dossier.

## 8. Interdits
- Ne pas lier ce travail au chtouca absolu, à Alpöge, à K3, à Planck–Hubble ou à la cosmologie sans théorème.
- Ne pas présenter la décomposition comme nouvelle avant la conclusion de l'étape 1.
- Ne contacter personne.
