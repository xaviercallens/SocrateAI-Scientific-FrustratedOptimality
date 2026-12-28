# PB, étage B — certificats Arb de racines réelles de séries tordues (28 déc. 2026)

Producteur : Claude. Méthode, configurations et prédictions figées dans `ADDENDUM_PB_B_2026-12-28.md` (tag `prereg/PINCE-PB-B`,
commit f81902f), avant le premier calcul de racine. Aucun palier n'est posé. Première V2 (agy) : **reject** (§5) ; corrections faites
le 28 déc. 2026, certificats refaits. Seconde V2 (agy) : **accept_with_notes** ; ses notes sur le vérificateur sont traitées (§6).
Troisième, quatrième et cinquième V2 (agy), sur le vérificateur seul : **reject** ; vérificateur réécrit (§7) puis corrigé (§8, §9).
Sixième V2 (agy) : **accept_with_notes**, aucun trou qui laisse passer un encadrement faux ; limites connues en §10.
Les certificats eux-mêmes n'ont été mis en cause par aucune de ces quatre dernières passes.

## 1. Ce qui est certifié

| id | cristal | T (premiers à −1) | F_χ(σ_a) | F_χ(σ_b) | racine réelle certifiée | zéro certifié de l'article 1 | prédiction |
|---|---|---|---|---|---|---|---|
| B0 | CsCl | {11} | F(1,873) = +0,0076591314287563… ± 3·10⁻²⁸ | F(1,893) = −0,0075861581734336… ± 4·10⁻²⁸ | dans (1,873 ; 1,893) | 1,8549 | tenue |
| B2 | CsCl | {7, 11, 19} | F(2,10) = +0,0108017380616337… ± 4·10⁻²⁸ | F(2,13) = −0,0106961684236386… ± 4·10⁻²⁸ | dans (2,10 ; 2,13) | 1,8549 | tenue |
| B1 | NaCl | {3, 5, 11, 17, 29} | F(1,79) = +0,095770295471 ± 6·10⁻¹³ | F(1,815) = −0,085552474735 ± 7·10⁻¹³ | dans (1,79 ; 1,815) | 1,7521 | tenue (non aveugle : configuration du PREREG 0.3) |

Les valeurs sont des boules Arb (les points de suspension marquent des milieux tronqués ; milieux complets dans `B/`). Leur rayon contient la queue directe, la queue en u et l'erreur de quadrature, chacune bornée
a priori (en-tête de `pb_stageB.py`). Le vérificateur `pb_check.py` recalcule ces trois bornes à partir des paramètres stockés.
Les rayons sont arrondis vers le haut. Il accepte les trois certificats (B1 sur `B/B1_nacl_bracket.json`, les deux bornes extraites du
fichier à trois points, ou sur `B/B1_nacl_3_5_11_17_29.json 1.79 1.815`) et refuse les 126 mutants, 31 des 32 certificats faux écrits par agy et 7 appels mal formés (`B/check_output.txt`, §2, §6 à §8 ; le
trente-deuxième relève d'une limite dite en §8).

**Conséquence, à deux conditions.** (i) La relation de Hecke de §3, dont dépendent les coefficients de toutes les séries tordues, et
(ii) Righetti, arXiv:1601.05212, Th. B (`literature.md`), théorème publié, non refait ni formalisé ici. Sous ces deux conditions : un zéro réel de F_χ avec σ₀ > 3/2 donne des zéros de Z de parties réelles aussi proches qu'on veut de σ₀. D'où
**σ*(CsCl) ≥ 2,10** (à 10⁻³³ près, §9), contre le demi-plan sans zéro certifié 2,310 : la pince de CsCl est **[2,10 ; 2,310]**.
Pour NaCl : **σ*(NaCl) ≥ 1,79** (à 10⁻³³ près), contre le demi-plan sans zéro certifié 2,24 : la pince de NaCl est **[1,79 ; 2,24]**. Cette configuration était déjà nommée dans le PREREG (0.3) : ce certificat n'est pas une prédiction aveugle. L'énoncé Lean de ce pont (`lean/Harmonic/BohrBridge.lean`, P4) n'est pas prouvé.

## 2. Contrôles (addendum §4)

| contrôle | résultat |
|---|---|
| C-direct, CsCl {11}, σ = 3 | évaluateur −0,155744710333978 ; somme directe (flottant, N = 3·10⁵) −0,155744710334 |
| C-direct, CsCl {7, 11, 19}, σ = 3 | −0,147210978413810 contre −0,147210978415 |
| C-direct, NaCl {3, 5, 11, 17, 29}, σ = 3 | −4,03153489284 ± 2·10⁻¹² contre −4,031534892835 (somme directe flottante, sans borne de troncature rigoureuse) |
| C-vac, NaCl, T = ∅, s = 1,75209738616538 + 9,41645709877172 i | \|Z(s)\| = 3,1·10⁻¹⁴ ; dérivée (différence centrée, h = 10⁻²⁰) ≈ −6,37 − 1,84 i ; pas de Newton 4,7·10⁻¹⁵ < 10⁻¹² : **tenu** |
| C-vac, NaCl, T = ∅, σ = 3 | −4,788443713891422 contre −4,788443713891 (somme directe) |
| C-mut (queue divisée par deux, PREREG, étendu après la V2) | 11 mutants par certificat (TAIL_U, TAIL_D, QERR divisés par deux ; signe recopié ; rayon sous les bornes ; q forgé ; premier ajouté à q constant ; points inversés ; points égaux ; t₀ minuscule avec N = 1 ; U réduit) et, après la seconde V2, 7 de plus (t₀ ou U en boule large, rayon nul, termes d'erreur négatifs, sign_re contradictoire, C-fourier en échec, segments mal comptés), puis 16 de plus après la troisième (§7) et 8 après la quatrième (§8), sur B0, B1 et B2 (`PB/pb_mutants.py`) : **126 mutants sur 126 refusés** |
| C-mut2 (facteur 2 retiré de β_p, γ_p) | −0,173512 contre −0,155745 : **échoue à C-direct, comme attendu** |
| C-neg (A₂) | non refait à l'étage B (limite dite dans l'addendum) ; étage X : 0/1024 |
| C-fourier (auto-contrôle) | Ŵ par restes chinois redonne W(n) à 2^{30−prec} près. Le seuil était trop strict pour le calcul NaCl à 128 bits (écart 1,3·10⁻³⁰, marqué « false ») et a été corrigé après coup. |

## 3. Ce qui n'est pas certifié, et les risques

- **La relation de Hecke** r₃(p²n) = (p + 1 − (−n/p)) r₃(n) − p r₃(n/p²) n'est **vérifiée ici que par force brute** (n ≤ 4000).
  Elle découle de ce que θ³ engendre M_{3/2}(Γ₀(4)), qui est de dimension 1, et de la formule de T(p²) en poids demi-entier
  (Shimura 1973 ; Koblitz, GTM 97, ch. IV §3). Les numéros exacts de proposition sont **à vérifier dans le texte**. Tous les
  certificats de l'étage B en dépendent. Les contrôles C-direct à 10⁻¹¹ rendent une erreur de formule très improbable. La V2 d'agy
  de l'étage X (`PB/V2_agy/REPORT.md`, étape 3) la redérive pour tout n et la transporte à b(n) pour p impair ; c'est un second
  raisonnement, pas une source relue. La même V2 a relevé une erreur de termes polaires dans `EVALUATOR.md` (N1) ; l'évaluateur de
  l'étage B utilisait déjà la bonne forme, −W(0) t₀^s / s.
- Les nœuds de Gauss–Legendre sont des boules Arb (`arb.legendre_p_root`) ; la borne d'erreur de quadrature est celle de
  Trefethen (ATAP, Th. 19.3), avec une majoration de l'intégrande sur l'ellipse de Bernstein tirée de la formule de Poisson.
  Cette majoration est écrite à la main : c'est le point à relire en premier.
- Le pont de Bohr est un théorème publié, pas un calcul : il n'est ni refait ni formalisé ici.
- L'évaluateur est en Python avec python-flint (Arb), pas en Rust : la consigne « boucles chaudes en Rust » n'est pas suivie ici. Le coût mesuré (3,4 heures-cœur) l'a rendu inutile pour ces trois points ; un portage serait nécessaire pour ZnS ou pour plus de premiers.
- ZnS n'est pas traité (son meilleur T contient 2).

## 4. Coût mesuré

Après correction : B0 : moins de 1 s par point ; B2 : 120 s sur 4 cœurs ; NaCl : 3 points (1,79 ; 1,815 ; 3) en 1 h 26 sur 4 cœurs, 3,4 heures-cœur en tout, soit environ 1,1 heure-cœur par point (plafond : 24 par point, 72 pour le lot), à 128 bits et 28 nœuds de Gauss–Legendre.

Reproduire : `$PY -I PB/pb_stageB.py cscl 11 B0.json 1.873 1.893` ; `$PY -I PB/pb_stageB.py cscl 7,11,19 B2.json 2.10 2.13 --jobs=4` ;
`$PY -I PB/pb_stageB.py nacl 3,5,11,17,29 B1.json 1.79 1.815 3 --jobs=4 --prec=128 --gl=28` ; `$PY -I PB/pb_check.py <certificat> [s_a s_b]`
(les deux points sont à donner pour un fichier à trois points) ; `$PY -I PB/pb_mutants.py <certificat à deux points> <étiquette>`.

## 5. Première V2 (agy) : reject, et corrections (28 déc. 2026)

Rapport : `PB/V2_agy_B/REPORT.md` (commit relu 745038b ; chemins locaux masqués). La V2 confirme l'aveuglement, TAIL_D, TAIL_U, la
majoration Mbound et les valeurs (26 chiffres sur B0, 22 sur B2, 5 à 7 sur les trois par une somme directe sans Hecke). Elle rejette
les certificats pour les raisons suivantes, toutes traitées ici. Les signes et les encadrements restaient vrais, avec une marge
supérieure à 10¹¹.

| constat | gravité | correction |
|---|---|---|
| F1 : borne de quadrature 16 fois trop petite. Une règle à GLn nœuds est la règle I_n de Trefethen avec n = GLn − 1 : le facteur est ρ^{−2(GLn−1)}, pas ρ^{−2 GLn}. Sur B1, QERR dominait et dépassait les rayons publiés. | majeur | exposant corrigé dans `pb_stageB.py` et `pb_check.py` ; B0, B1, B2 refaits. Rayons de B1 : 5·10⁻¹⁴ → 6 et 7·10⁻¹³ ; σ = 3 : 2·10⁻¹². |
| F2 : trous du vérificateur (q non relu, points inversés ou égaux, TAIL_D négatif hors domaine, U tronqué, marge 0,999) | moyen | `pb_check.py` réécrit : q = ∏T, premiers impairs distincts, deux points réels s_a < s_b, domaine des bornes (t₀ > 0, πNt₀ > 2(σ_sup − 1), rapport < 1), U stocké exact (`U_exact`), arrondis vers l'extérieur, sans marge. Les anciens certificats sans `U_exact` sont refusés. Chaque trou est un mutant (§2). |
| F3 : mauvaise extrémité de boule pour rez < 1 dans Mbound et TAIL_D | mineur | on prend le maximum des deux extrémités (`amax`). |
| F4 : §1 ne nommait qu'une condition ; rayon de σ = 3 arrondi vers le bas (4,08 → 4) ; commande de reproduction inopérante sur le fichier à trois points | mineur | deux conditions nommées ; arrondis vers le haut ; `pb_check.py <certificat> s_a s_b`. |
| F5 : écarts à l'addendum non dits | note | voir ci-dessous. |

**Écarts à l'addendum (F5).** L'addendum n'est pas modifié ; les écarts sont dits ici. (a) L'addendum annonçait `acb.integral` à 256 bits ;
le code utilise Gauss–Legendre avec une borne de Bernstein écrite à la main, à 128 bits pour B1 (256 bits, la valeur par défaut, pour B0
et B2). (b) L'addendum annonçait C-direct à N = 200 000 avec borne de troncature ; `cdirect_float.py` somme en flottant double
jusqu'à N = 300 000, sans borne de troncature rigoureuse. C-direct est donc un contrôle de cohérence, pas une certification.
(c) Le seuil de l'auto-contrôle C-fourier a été changé après coup (§2).

## 6. Seconde V2 (agy) : accept_with_notes (28 déc. 2026)

Rapport : `PB/V2_agy_B2/REPORT.md` (commit relu 924e51c). F1 à F5 sont jugés résolus : l'exposant ρ^{−2(GLn−1)} est redérivé, Mbound et
TAIL_D sont confirmés, B0 est rejoué bit pour bit et recalculé par un évaluateur indépendant (tanh-sinh à 333 bits) à l'intérieur de
chaque boule. Les certificats ne sont pas en cause. La V2 a en revanche percé le vérificateur seul, avec quatre certificats faux qu'il
acceptait. Tous sont maintenant refusés (`B/check_output.txt`, dernières lignes) :

| constat | gravité | correction dans `pb_check.py` |
|---|---|---|
| B2-F1 : t₀ ou U écrits comme boules larges : la boucle des segments s'arrête sur une comparaison indécise et QERR vaut 0 | moyen | t₀ et U doivent être des nombres simples (pas de boule, rayon relatif < 2⁻¹⁰⁰) ; chaque comparaison de segment doit être décidée ; le nombre de segments doit être celui stocké |
| B2-F2 : précision de travail fixée à 128 bits : un rayon nul écrit à 256 bits devient un rayon de conversion | moyen | précision = celle du certificat ; rayon explicite et positif exigé |
| B2-F3 : arguments de ligne de commande mal formés, absents ou inversés acceptés | mineur | exactement 0 ou 2 points, s_a < s_b, chacun désignant un seul point du certificat |
| B2-F4 : termes d'erreur négatifs, sign_re contradictoire, C-fourier en échec acceptés | mineur | termes d'erreur ≥ 0, sign_re égal au signe recalculé, C-fourier exigé |
| B2-F5 : leçon absente de `LL.md` ; milieux tronqués sans le dire ; assertion morte dans `pb_stageB.py` | note | LL-49 ; points de suspension dans §1 ; assertion retirée (sans effet sur les sorties) |

Ce durcissement a été écrit après coup, par le producteur ; la troisième lecture par agy l'a percé à son tour (§7).

## 7. Troisième V2 (agy), sur le vérificateur : reject, et réécriture (28 déc. 2026)

Rapport : `PB/V2_agy_B3/REPORT.md` (commit relu dc1c038). Les trois certificats restent valides et acceptés ; le refus porte sur le
vérificateur durci de §6. agy lui a fait accepter huit certificats faux et refuser deux certificats valides :

- B3-F1 : Re s écrit comme une boule large ; le `max()` de Python sur des boules qui se recouvrent ne donne pas un majorant, d'où
  Wmax et TAIL_D sous-estimés. La même construction était dans `pb_stageB.py` (sans effet ici, ses points sont des boules de rayon
  10⁻³⁴ ; B0 rejoué à l'identique après correction).
- B3-F2, F3 : rayon nul écrit, masqué par le rayon de conversion décimal-binaire ; précision fantaisiste ramenée à 128 bits.
- B3-F4 : valeurs ou termes d'erreur infinis.
- B3-F5, F6, F8 : `s` écrit comme une chaîne, T vide avec `q = true`, booléens, flottants et chiffres Unicode pris pour des entiers.
- B3-F7 : partie imaginaire non nulle, écart C-fourier au-dessus de son seuil, termes stockés plus grands que le rayon.
- B3-FR1, FR2 (refus à tort) : t₀ non dyadique écrit comme boule ; fin de segment 2u qui recouvre U.

Plutôt que de boucher un trou de plus, `pb_check.py` est réécrit autour d'un schéma strict : clés connues seulement, types JSON
exacts (`type(x) is int`), nombres écrits en chaînes ASCII décimales ou en boules `[m +/- r]` et finis, rayon lu dans la chaîne,
Re s, t₀ et U de rayon relatif < 2⁻¹⁰⁰, T non vide (test de primalité avec `isqrt`), 128 ≤ prec ≤ 4096, seuil C-fourier relu,
partie imaginaire contenant 0, Wmax, sum_abs_What, U et le nombre de segments égaux aux valeurs recalculées, rayon au moins égal au
plus grand des termes stockés et recalculés. Une fin de segment qui recouvre U ferme le dernier segment avec la boule réunion. Les
maxima de boules sont pris sur les bornes supérieures, ici et dans `pb_stageB.py`. Résultat (`B/check_output.txt`) : les trois
certificats, le certificat valide FR1 et un certificat à T non trié sont acceptés ; 102 mutants (16 nouveaux), les 23 certificats
faux d'agy et 6 appels mal formés sont refusés. FR2 est refusé pour la bonne raison : ses valeurs contiennent 0.

Ce vérificateur a été attaqué trois fois et percé trois fois ; il est encore l'œuvre du producteur. La quatrième lecture l'a percé
encore (§8).

## 8. Quatrième V2 (agy), sur le vérificateur réécrit : reject, et corrections (28 déc. 2026)

Rapport : `PB/V2_agy_B4/REPORT.md` (commit relu ea3a074). Certificats intacts. agy a fait accepter neuf certificats faux et refuser
deux certificats valides :

- **B4-F1 (majeur)** : avec t₀ = 10⁴⁵, N = 1, GLn = 1, le terme a₂ de la majoration de E divisait par une boule contenant 0 ; le
  NaN obtenu était choisi par la comparaison, puis effaçait QERR (vrai QERR > 10⁸⁹, déclaré 0). Correction : a₂ n'est pris que si
  son dénominateur est positif et s'il est fini (ici et dans `pb_stageB.py`, sans effet sur les sorties) ; toute quantité
  recalculée doit être finie, et les comparaisons sont écrites pour qu'un NaN refuse.
- **B4-F2** : la fermeture par boule réunion gardait les constantes de l'ellipse valables pour u₂ ≤ 2u₁. Correction : U doit être
  le décimal simple qu'écrit `pb_stageB.py`, et Re z ≥ m − (17/8)h, |z| ≤ m + (17/8)h sont calculés pour chaque segment
  (0,4375 u et 2,5625 u pour u₂ = 2u₁, les constantes d'avant).
- **B4-F3** : rayon de valeur sous la précision de travail. Correction : rayon ≥ 2^−prec fois le milieu. Ce qui est certifié est la
  valeur au milieu du s stocké (un binaire exact) ; l'encadrement suit par les valeurs intermédiaires.
- **B4-F5 à F9** : boules larges pour Wmax, U et les termes d'erreur, rayons négatifs écrits, retour à la ligne final, champs
  `seconds` et `note`, contrôles supplémentaires, clés JSON en double, points non sélectionnés non validés. Correction : rayons
  relatifs plafonnés, rayon non signé et chaîne entière, `controls` = {C-fourier}, clés en double refusées, schéma vérifié sur
  tous les points.
- **FR1, FR2** : s écrit à 30 chiffres (rayon relatif 2⁻⁹⁹·⁷) refusé ; fichier à trois points avec un point complexe refusé.
  Correction : s précis à 2⁻⁹⁵ ; les points complexes sont admis hors encadrement.

**Limite dite, non corrigée (B4-F4).** Le vérificateur ne recalcule pas le contrôle C-fourier ; il lit la précision déclarée
`prec` et l'écart déclaré. Un certificat vrai dont on gonfle `prec` et met l'écart à 0 reste accepté (`V2_agy_B4/wrong_certs/wc4`).
Les valeurs et les rayons de ce fichier restent vrais ; seule la métadonnée est fausse, et elle n'entre dans aucune borne. Recalculer
C-fourier demanderait de refaire les q = 81 345 coefficients de Fourier de B1, ce que le vérificateur ne fait pas.

Résultat (`B/check_output.txt`) : les trois certificats et cinq certificats valides d'agy sont acceptés ; 126 mutants (8 nouveaux),
31 des 32 certificats faux d'agy (wc4 mis à part) et 7 appels mal formés sont refusés.

## 9. Cinquième V2 (agy) : reject sur ce que certifie le vérificateur, et correction (28 déc. 2026)

Rapport : `PB/V2_agy_B5/REPORT.md` (commit relu e861727). Certificats intacts. On a demandé à agy de classer chaque trou : (S) le
fichier accepté implique un encadrement faux, (M) métadonnée seule. Quatre trous (S), tous à l'échelle 10⁻³⁰ autour d'une racine
placée exprès : le vérificateur disait certifier F au milieu binaire de chaque s stocké, alors que `pb_stageB.py` évalue sur sa
boule d'entrée, et que ce milieu dépend de la précision déclarée et de l'arrondi décimal-binaire (B5-F1, F3, F4) ; la sélection par
la ligne de commande acceptait un point voisin (B5-F2). Quatre trous (M) : boules de s qui se recouvrent, plancher de rayon,
partie imaginaire, points non sélectionnés ; un refus à tort au-delà de 16 points.

**Correction.** Le vérificateur certifie maintenant ce que le calcul établit vraiment : chaque boule de valeur contient F en un point
réel de la boule de s stockée (les bornes d'erreur valent sur toute la boule), les deux boules de s sont disjointes et ordonnées,
donc F a une racine réelle dans l'enveloppe fermée [inf s_a, sup s_b], qu'il imprime arrondie vers l'extérieur. Les points de la
ligne de commande ne font que choisir les points stockés dont la boule les contient. Pour les trois certificats l'enveloppe est
l'intervalle annoncé élargi de 5·10⁻³⁴ de chaque côté, par exemple [2,0999…9949 ; 2,1300…0031] pour B2. Les bornes inférieures de σ*
s'entendent donc à 10⁻³³ près. Plafond porté à 10 000 points.

Résultat (`B/check_output.txt`) : les trois certificats et six certificats valides d'agy sont acceptés ; 126 mutants, 7 appels mal
formés et tous les certificats faux des passes 2 à 4 (sauf la limite dite wc4 de §8) sont refusés. Les huit certificats de la
cinquième passe sont soit refusés, soit acceptés avec une enveloppe qui contient la racine placée par agy. La sixième passe l'a
confirmé (§10).

## 10. Sixième V2 (agy) : accept_with_notes ; fin de la boucle et limites connues (28 déc. 2026)

Rapport : `PB/V2_agy_B6/REPORT.md` (commit relu ec7700f). Le contrat de §9 est jugé sain : `pb_stageB.py` évalue sur une boule
contenue dans la boule de s stockée, l'enveloppe imprimée est arrondie vers l'extérieur, et la limite B4-F4 ne peut plus rendre une
enveloppe fausse. Les quatre trous (S) de la cinquième passe sont fermés. Sur dix nouveaux certificats faux, quatre tentatives (S)
sont refusées ; les six autres, acceptés, impriment une enveloppe qui contient la vraie racine : métadonnées seulement (M).

Corrigé après coup : la borne inférieure imprimée doit dépasser 3/2 (B6-F1) ; les boules de s doivent être précises à 2⁻⁹⁰ (B6-F2) ;
commentaire périmé et appel à quatre arguments de wc8 dans `B/check_output.txt` (B6-F5).

La boucle de vérification du vérificateur s'arrête ici : six passes, aucun trou (S) restant. **Limites connues, toutes (M)**, qui
ne peuvent pas rendre faux un encadrement imprimé :
- C-fourier et la précision déclarée ne sont pas recalculés (B4-F4).
- Le plancher de rayon 2^−prec |milieu| ne voit pas les annulations internes de l'évaluation (B6-F3) : un rayon trop petit est,
  comme un milieu déplacé, une affirmation de l'évaluation, que seule une réévaluation indépendante peut juger.
- En mode à quatre arguments, les points non sélectionnés ne passent que le contrôle de schéma ; les termes d'erreur stockés peuvent
  dépasser les bornes recalculées, pourvu que le rayon les couvre (B6-F4).

Bilan du vérificateur (`B/check_output.txt`) : les trois certificats et les certificats valides d'agy sont acceptés ; 126 mutants
et 7 appels mal formés sont refusés ; les certificats faux d'agy des six passes sont refusés ou acceptés avec une enveloppe vraie,
sauf wc4 de la quatrième passe (limite B4-F4, valeurs vraies).
