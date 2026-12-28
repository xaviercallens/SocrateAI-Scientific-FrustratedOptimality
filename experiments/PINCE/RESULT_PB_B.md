# PB, étage B — certificats Arb de racines réelles de séries tordues (28 déc. 2026)

Producteur : Claude. Méthode, configurations et prédictions figées dans `ADDENDUM_PB_B_2026-12-28.md` (tag `prereg/PINCE-PB-B`,
commit f81902f), avant le premier calcul de racine. Aucun palier n'est posé ; V2 (agy) due.

## 1. Ce qui est certifié

| id | cristal | T (premiers à −1) | F_χ(σ_a) | F_χ(σ_b) | racine réelle certifiée | zéro certifié de l'article 1 | prédiction |
|---|---|---|---|---|---|---|---|
| B0 | CsCl | {11} | F(1,873) = +0,0076591314287563 ± 3·10⁻²⁸ | F(1,893) = −0,0075861581734336 ± 4·10⁻²⁸ | dans (1,873 ; 1,893) | 1,8549 | tenue |
| B2 | CsCl | {7, 11, 19} | F(2,10) = +0,0108017380616337 ± 4·10⁻²⁸ | F(2,13) = −0,0106961684236386 ± 4·10⁻²⁸ | dans (2,10 ; 2,13) | 1,8549 | tenue |
| B1 | NaCl | {3, 5, 11, 17, 29} | F(1,79) = +0,0957702954708 ± 5·10⁻¹⁴ | F(1,815) = −0,0855524747354 ± 5·10⁻¹⁴ | dans (1,79 ; 1,815) | 1,7521 | tenue (non aveugle : configuration du PREREG 0.3) |

Les valeurs sont des boules Arb. Leur rayon contient la queue directe, la queue en u et l'erreur de quadrature, chacune bornée
a priori (en-tête de `pb_stageB.py`). Le vérificateur `pb_check.py` recalcule ces trois bornes à partir des paramètres stockés.
Il accepte les trois certificats (B1 sur `B/B1_nacl_bracket.json`, les deux bornes seules) et refuse les huit mutants (`B/check_output.txt`).

**Conséquence (conditionnelle à un théorème publié, non formalisé).** Righetti, arXiv:1601.05212, Th. B (`literature.md`) s'applique
ici : un zéro réel de F_χ avec σ₀ > 3/2 donne des zéros de Z de parties réelles aussi proches qu'on veut de σ₀. D'où
**σ*(CsCl) ≥ 2,10**, contre le demi-plan sans zéro certifié 2,310 : la pince de CsCl est **[2,10 ; 2,310]**.
Pour NaCl : **σ*(NaCl) ≥ 1,79**, contre le demi-plan sans zéro certifié 2,24 : la pince de NaCl est **[1,79 ; 2,24]**. Cette configuration était déjà nommée dans le PREREG (0.3) : ce certificat n'est pas une prédiction aveugle. L'énoncé Lean de ce pont (`lean/Harmonic/BohrBridge.lean`, P4) n'est pas prouvé.

## 2. Contrôles (addendum §4)

| contrôle | résultat |
|---|---|
| C-direct, CsCl {11}, σ = 3 | évaluateur −0,155744710333978 ; somme directe (flottant, N = 3·10⁵) −0,155744710334 |
| C-direct, CsCl {7, 11, 19}, σ = 3 | −0,147210978413810 contre −0,147210978415 |
| C-direct, NaCl {3, 5, 11, 17, 29}, σ = 3 | −4,031534892839 ± 4·10⁻¹³ contre −4,031534892835 |
| C-vac, NaCl, T = ∅, s = 1,75209738616538 + 9,41645709877172 i | \|Z(s)\| = 3,1·10⁻¹⁴ ; dérivée (différence centrée, h = 10⁻²⁰) ≈ −6,37 − 1,84 i ; pas de Newton 4,7·10⁻¹⁵ < 10⁻¹² : **tenu** |
| C-vac, NaCl, T = ∅, σ = 3 | −4,788443713891422 contre −4,788443713891 (somme directe) |
| C-mut (queue divisée par deux, PREREG) | TAIL_U, TAIL_D, QERR divisés par deux, et signe recopié, sur B0 et B2 : **8 mutants sur 8 refusés** |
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

B0 : 2 s ; B2 : 147 s sur 4 cœurs ; NaCl : 3 points (1,79 ; 1,815 ; 3) en 1 h 21 sur 4 cœurs, 3,3 heures-cœur en tout, soit environ 1,1 heure-cœur par point (plafond : 24 par point, 72 pour le lot), à 128 bits et 28 nœuds de Gauss–Legendre.

Reproduire : `$PY -I PB/pb_stageB.py cscl 11 B0.json 1.873 1.893` ; `$PY -I PB/pb_stageB.py cscl 7,11,19 B2.json 2.10 2.13 --jobs=4` ;
`$PY -I PB/pb_stageB.py nacl 3,5,11,17,29 B1.json 1.79 1.815 3 --jobs=4 --prec=128 --gl=28` ; `$PY -I PB/pb_check.py <certificat>`.
