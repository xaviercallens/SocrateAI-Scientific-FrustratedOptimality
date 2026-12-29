# P-C, étage 0 : σ*(NaCl) par la structure de Hecke — résultat (29 déc. 2026)

Producteur : Claude (XAVGAMSRV). Pré-enregistrement `PREREG_PC0.md` (tag `prereg/SIGMA-PC-0`), addendum daté
`ADDENDUM_PC0_a1.md` (tag `prereg/SIGMA-PC-0a1`, figé avant P = 401, 797, 1597). Aucun palier n'est posé.
**V2 agy (VR-30) : accept_with_notes** ; ses notes D1–D7 sont traitées en place (marques [D…]) et résumées au §6.
`paper/` n'est pas touché.

## 1. Réponse courte

1. **Structure (identité S).** Pour σ > 3/2 et tout point φ du tore de Bohr,
   Z_φ(s) = (1 − χ(4)4^{−s})^{−1} Π_{p impair} [(1 − χ(p)²p^{−2s})(1 − pχ(p)²p^{−2s})]^{−1} · G_φ(s),
   où la série réduite G n'a de coefficients qu'en u·m·k² (u ∈ {1, 2, 4}, m impair sans carré, k impair sans carré premier à m) :
   g(mk²) = −r₃(m)μ(k)J(−m,k), g(4mk²) = 2r₃(m)μ(k)J(−m,k), g(2mk²) = r₃(2m)μ(k)J(−2m,k).
   Les zéros rebelles de NaCl sont exactement ceux de G, **une somme infinie de produits eulériens** :
   G_φ(s) = −(1 − 2χ(4)4^{−s}) Σ_m r₃(m)χ(m)m^{−s} Π_{p∤2m}(1 − (−m/p)χ(p)²p^{−2s}) + χ(2)2^{−s} Σ_m r₃(2m)χ(m)m^{−s} Π_{p∤2m}(1 − (−2m/p)χ(p)²p^{−2s}),
   m impair sans carré ; chaque produit est l'inverse d'une fonction L quadratique en 2s tordue par χ², sans son facteur en 2 [D4].
   Les poids r₃(m) sont des nombres de classes (Gauss).
   Statut [D5] : S est un **théorème conditionnel à (H)** (prouvée, `PINCE/PB/HECKE.md`) et à r₃(4n) = r₃(n) ; dérivation refaite
   à la main par agy. Contrôle fini : 0 écart pour n ≤ 2·10⁵, chez moi avec r₃ par FFT flottante arrondie (pas en entiers exacts),
   chez agy en entiers exacts (FLINT et accumulation entière). L'identité est probablement classique (Borwein–Choi 2003 ; fonction
   zêta de Shintani des formes binaires) : **je n'ai lu ni l'un ni l'autre** [D4] ; rien n'est revendiqué pour elle.
2. **Estimation numérique (palier X).** Le plus grand σ trouvé où G s'annule sur le tore des premiers ≤ P :

   | P | 41 | 97 | 199 | 401 | 797 | 1597 |
   |---|---|---|---|---|---|---|
   | σ_max (N = 2·10⁵) | 1,8701 | 1,8972 | 1,9173 | 1,9252 | 1,9307 | 1,9344 |
   | σ_max (N = 10⁵) | 1,8700 | 1,8971 | 1,9171 | 1,9250 | 1,9305 | — |
   | SLSQP arrêté à 500 itérations (status 9) [D2] | 0/64 | 0/64 | 0/64 | 1/16 | **16/16** | **16/16** |

   Chaque valeur est un vrai zéro (polissage de Newton, résidu relatif < 10⁻¹⁰) : c'est une **minoration** de σ_max(P, N).
   Pour P = 41, c'est déjà au-dessus du zéro certifié 1,855 et de l'étage X de PB2 (1,851) : la recherche suit le pli de la variété
   des zéros au lieu de balayer σ. agy retrouve 1,8701154 et 1,9173798 avec cinq méthodes à lui (sans SLSQP), et ne les bat pas.
3. **Lecture [D3, corrigée].** La croissance de σ_max(P) ralentit (incréments 0,027 ; 0,020 ; 0,008 ; 0,0055 ; 0,0037), mais ces
   valeurs sont **biaisées vers le bas** pour P ≥ 797 : SLSQP non convergé, plancher de la grille 10⁻⁴ (jusqu'à 10⁻⁴ perdu),
   et lissage (1 − n/N)² qui écrase les grands premiers (−9 % sur la couronne (797, 1597], −24 % au-delà, rien au-delà de N).
   Extrapolations a posteriori, non figées : 1,942 (puissance sur les trois derniers points, zéro degré de liberté) ; 1,945–1,946
   (corrections de lissage d'agy). Les modèles figés d'a1 divergeaient entre eux (M1 : 2,095 ; M2 : non borné) et ont tous deux
   surestimé les trois nouveaux points ; ils ne donnent pas de valeur. **Ce qu'on peut dire** : σ*(NaCl) ≳ 1,934 en flottant,
   vraisemblablement un peu au-dessus de 1,94 ; la pince certifiée reste [1,855 ; 2,24], et son écart est surtout du côté haut.

## 2. Notes des prédictions figées

| prédiction | énoncé | issue |
|---|---|---|
| P1 | identité S, n ≤ 2·10⁵ (85 %) | **tenue** : 0 écart ; les bras faux (a) J(m,k), (b) facteur 1, (c) μ omis échouent (14 295, 17 829, 19 084 écarts ; agy : mêmes nombres) |
| P3a | σ_max(41) ≥ 1,853 (90 %) | **tenue** : 1,8701 |
| P3b | σ_max(41) ∈ [1,855 ; 1,90] (70 %) | **tenue** |
| P3c | Δ(199 − 41) ∈ [0,005 ; 0,06] (55 %) | **tenue** : 0,0472 |
| P3d | σ_max(199) < 2,0 (90 %) | **tenue** |
| H_sat (bras concurrent) | Δ(199 − 41) < 0,002 ; puis (a1) σ_max(797) − σ_max(199) < 0,01 | **perd** les deux fois (0,047 ; 0,0134, de peu, avec une valeur à 797 biaisée vers le bas) |
| A1 | σ_max(401) ∈ [1,930 ; 1,942] (70 %) | **perdue** : 1,9252 |
| A2 | σ_max(797) ∈ [1,945 ; 1,962] (65 %) | **perdue** : 1,9307 |
| A3 | σ_max(1597) ∈ [1,955 ; 1,985] (60 %) | **perdue** : 1,9344 |
| A4 | M1 (puissance) plus proche que M2 (log) (50 %) | tenue à la lettre, sans portée : les deux manquent les trois cibles de 0,010 à 0,030 |
| bras faux de croissance | σ_max(1597) ≥ 2,24 ⇒ bug | ne mord pas |

Les modèles d'a1, ajustés sur trois points, extrapolaient mal : c'est un échec de prévision, écrit tel quel.

**Prédiction d'origine de P-C** (« non en l'état ; borne haute analytique < 2,24 [sur le tore des premiers ≤ 41, D6] possible, 30 % ») :
- premier membre **tenu**. La raison est structurelle : G est une somme **infinie** de produits eulériens, hors du cadre fini de
  Bombieri–Ghosh (Th. 7). Le calcul la soutient sans la prouver : σ_max(P) ne sature pas jusqu'à P = 797 au moins [D7].
- second membre : la dominance d'un terme de G donne 2,2736 en flottant (contre 2,2895 pour Z) : pas < 2,24 par cette voie.
  La voie « boîtes sur G » n'est pas faite (étage 1A proposé).

## 3. Contrôles

- A₂ (6ζ(s)L(s, χ₋₃), produit eulérien) : aucun zéro trouvé depuis 64 départs à σ ∈ {1,05 ; 1,2 ; 1,5 ; 1,8}. Fait à P = 41
  seulement, comme pré-enregistré [D7].
- C-Z (seconde main, coefficients b de NaCl) : σ_max(41) = 1,8700 contre 1,8701 pour G (tolérance 0,005). P = 41 seulement [D7].
- Dérive N = 10⁵ → 2·10⁵ : au plus 2·10⁻⁴ (tolérance 0,01), toujours positive. Elle ne mesure pas le biais du lissage sur les
  premiers alignés par l'optimiseur [D3].
- Point certifié de PB2 : |G_N|/Σ|g w n^{−σ}| = 9,4·10⁻⁶ (N = 2·10⁵), 2,4·10⁻⁵ (N = 10⁵), < 10⁻³ requis ; sur Z : 5,8·10⁻⁵.
- Résidu relatif des zéros retenus : ≤ 8,3·10⁻¹¹ (seuil 10⁻¹⁰ ; le dénominateur est la somme pondérée Σ|g w n^{−σ}|, un peu plus
  stricte que celle écrite au gel) [D1, D6].
- Les 64 (ou 16) départs donnent chaque fois la même valeur polie à 10⁻⁴ près ; agy : une seule paire de bassins conjugués.

## 4. Écarts déclarés

- Boucle chaude en numpy vectorisé, pas en Rust (déclaré au gel). **La règle du gel « port en Rust si un σ_max dépasse 10 min »
  n'a pas été suivie** : trois calculs l'ont dépassée (615 s, 891 s, 1545 s). Écrit ici, pas réécrit [D6].
- 16 départs au lieu de 64 pour P ≥ 401 (addendum a1). Le journal imprime « 16/64 » : défaut d'affichage, sans effet.
- [D1] Ce fichier a d'abord été rédigé avant la fin de quatre des cinq calculs d'a1 ; les nombres ont été vérifiés et corrigés
  une fois tous les calculs finis (V2 sur la première version).
- Message de commit du gel : marque d'ordre d'octets en tête (encodage PowerShell) ; sans effet sur le contenu.
- Coût : 1,44 h-cœur de recherche (somme des 13 calculs), plus le test d'identité ; plafond 6 h-cœur ; priorité BelowNormal.

## 5. Ce que cela ne dit pas

- Rien de certifié de nouveau : 1,9344 est un zéro flottant d'une série tronquée et lissée (palier X).
- L'extrapolation au-delà de 1,934 est a posteriori et dépend du modèle.
- Le maximum trouvé pourrait être local en grande dimension (251 phases pour P = 1597) ; agy ne l'a contrôlé que pour P ≤ 199.

## 6. V2 agy (VR-30) : accept_with_notes

Rapport : `V2_agy/REPORT.md` (Gemini, autre famille ; code indépendant ; `exact_tables_N200000.npz`, 6,4 Mo, n'est pas versionné :
`v2_task2_identity.py` le régénère en quelques secondes). Confirmés : la dérivation de S à la main ; S en entiers
exacts (0 écart, mêmes comptes des bras faux) ; les zéros de P = 41 et 199 par somme directe ; σ_max(41) et σ_max(199) par cinq
méthodes, non battus. Notes, toutes traitées ci-dessus :
- D1 (moyen) : résultat rédigé avant la fin des calculs ; résidu « ≤ 7·10⁻¹¹ » faux (8,2·10⁻¹¹). Corrigé.
- D2 (moyen) : SLSQP non convergé (status 9) à P = 797 et 1597, non signalé. Ajouté au tableau ; valeurs lues comme minorations.
- D3 (moyen) : « σ* probablement près de 1,94 (± 0,01) » trop affirmatif ; biais du lissage et du plancher ; écart M1–M2 omis
  alors que l'addendum l'exigeait. Lecture réécrite.
- D4 (mineur) : sources non lues non rappelées ; formule abrégée sans χ² ni facteur en 2. Corrigé.
- D5 (mineur) : « exacte » pour un r₃ par FFT ; statut de S non dit. Corrigé.
- D6 (mineur) : règle Rust réécrite en silence ; coût ; dénominateur du résidu ; « sur le tore des premiers ≤ 41 » perdu ;
  « 16/64 ». Corrigés ou déclarés.
- D7 (mineur) : contrôles à P = 41 seulement ; conclusion « dépend de premiers arbitrairement grands » trop forte. Corrigé.

**Observation géométrique d'agy (utile pour l'étage 1A).** L'image K(σ) = {G_φ(σ)} est **non convexe près de 0** : il y a une
fente le long de l'axe réel. 0 reste dans l'enveloppe convexe de K(σ) sur environ 0,02 au-dessus de σ_max(P) (jusqu'à ≈ 1,893
pour P = 41, entre 1,925 et 1,940 pour P = 199). Une borne haute par hyperplans séparateurs ou relaxation convexe ne peut donc
pas être serrée ; il faut des boîtes assez fines pour résoudre la fente.

## 7. Propositions (chacune à pré-enregistrer à part)

- **Étage 1A, borne haute certifiée sur G** : arbre de boîtes de F33 appliqué à g, bloc 2-adique traité exactement, boîtes
  assez fines pour la fente. Bras faux intégré : toute borne < 1,9344 contredit un zéro flottant robuste et signale un bug.
- **Étage 1B, borne basse certifiée > 1,855** : certifier un zéro de σ ≈ 1,86–1,87 sur un tore où l'évaluateur Ψ de PB2 reste
  calculable (q produit de 6 à 7 premiers). Prédiction à figer : σ_max sur T* ∪ {un premier} ≥ 1,86.
- **Étage 1C, mesure propre de σ_max(P)** : SLSQP convergé (ou continuation d'agy), sans plancher, N croissant avec P et sans
  lissage pour les premiers alignés, P jusqu'à 3 200 ; boucle en Rust.
- **Étage 1D, théorie** : un modèle aléatoire (nombres de classes comme rayons) pour prévoir σ* sans calcul, à confronter au 1,94.
