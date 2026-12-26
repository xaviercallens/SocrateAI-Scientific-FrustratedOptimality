# Z0-b — Tableau : produit eulérien ou non (26 déc. 2026, brouillon à compléter dans le dépôt)

Rempli depuis le README et `RESULTS_LOG.md` (lecture du 25 déc., branche principale seulement).
« ? » = non vérifié par moi dans le dépôt : à compléter par Claude Code avec le fichier exact.

| Série | Produit eulérien | Factorisation exacte | Preuve / source | Type Riemann couvert | Zéros au-delà de l'abscisse certifiés |
|---|---|---|---|---|---|
| A2 | oui | ∝ ζ·L(χ₋₃) | classique ; Lean ? (L1 « ouvert » dans GOAL.md) | types 1–3 | non |
| Réseau carré ℤ² | oui | 4·ζ·L(χ₋₄) | classique (Jacobi) ; Lean : hypothèse explicite | types 1–3 | non |
| Damier 2D (charges ±) | à un facteur près | −4(1−2^(1−s))·ζ·L(χ₄) | `Harmonic.Checkerboard` (hypothèse de Jacobi explicite) | types 1–2 | non — **cas limite** : le facteur 1−2^(1−s) a ses zéros *sur* la droite Re s = 1, pas au-delà (F44 W1 : bandes certifiées jusqu'à 1,50) |
| Triangulaire √3×√3 | oui (à vérifier) | 6·ζ·L(χ₃) | `Harmonic.Triangular` (hypothèse `eisenstein`) | types 1–2 | non |
| E8 | oui | ∝ ζ(s)·ζ(s−3) | classique | type 1 | non |
| x² + 5y² (témoin Z0-c) | **non** | ζ·L(χ₋₂₀) + L(χ₋₄)·L(χ₅) (somme) | ce lot, exact jusqu'à 10⁴ | non (somme) | théorème (†) ; **aucun trouvé** pour t ≤ 200 |
| Leech | **non** | A·ζ(s)ζ(s−11) − A·L(Δ,s) | classique | partie Eisenstein seulement | **oui** (F1, F5, F8) |
| 23 Niemeier à racines | **non** | A·ζ(s)ζ(s−11) + c·L(Δ,s) | classique | partie Eisenstein seulement | ? (F21 ; lots N2, N3) |
| NaCl chargé | **non** | aucune connue | — | non | **oui** (F22b, F37) |
| CsCl chargé | **non** | aucune connue | — | non | **oui** (F22c-cert, F45) |
| ZnS (blende) | **non** | aucune connue | — | non | **oui** (F22c-cert, F45) |
| Diamant | **non** | aucune connue | — | non | **oui** (F22b) |
| pent2 | **non** | aucune connue | — | non | **oui** (F30, F39) |
| Cuprite, pérovskite | **non** | aucune connue | — | non | non (F47 : étage X seulement) |
| Wurtzite | **non** | aucune connue | — | non | non (F48 : étage X, prédiction ratée) |
| Chaîne de Fibonacci | **non** | ? | F27 | non | oui, un zéro (B proposé) ? |

## Contrôle demandé par la consigne

Aucune ligne n'a à la fois « produit eulérien : oui » et « zéros au-delà certifiés : oui ».
**Pas d'alerte.** Le damier est le cas à expliquer dans le texte : produit eulérien *fois* un facteur
élémentaire dont les zéros sont sur le bord, ce qui n'est pas un contre-exemple.

## Complément du rejoueur (Claude Code, 26 déc. 2026) — cases « ? » relues dans le dépôt au tag v3.16.3

Rédigé avec l'assistance d'une IA. Le tableau d'origine ci-dessus n'est pas modifié ; les lignes ci-dessous le précisent.
Aucun palier n'est posé ici.

| Série | Case complétée | Fichier exact | Ce que le fichier prouve, et sous quelle hypothèse |
|---|---|---|---|
| A2 et « Triangulaire » | **même réseau** (forme x² + xy + y²) ; les deux lignes n'en font qu'une | `lean/Harmonic/Triangular.lean`, théorème `triangular_factorisation` ; `lean/Harmonic/Chi3Mathlib.lean`, théorème `triangular_factorisation_LFunction` | Σ r(n) n^(−s) = 6·ζ(s)·L(s, χ₃) pour Re s > 1, **sous l'hypothèse explicite `eisenstein`** (r(n) = 6 Σ_{d∣n} χ₃(d), absente de Mathlib). L'en-tête du fichier dit « not independently verified; no tier set ». Le « ? » de la ligne A2 se lit donc : Lean oui, conditionnel à `eisenstein`. |
| Damier 2D | fichier confirmé | `lean/Harmonic/Checkerboard.lean`, théorème `checkerboard_factorisation` | conditionnel à l'hypothèse explicite `jacobi` (r₂(n) = 4 Σ_{d∣n} χ₄(d), absente de Mathlib) |
| Réseau carré ℤ² | pas de théorème propre | — | la factorisation 4·ζ·L(χ₋₄) n'apparaît que comme l'hypothèse `jacobi` de `Checkerboard.lean` ; aucun fichier ne la prouve |
| E8 | pas de fichier Lean trouvé pour la factorisation | — | « classique » reste une citation, non relue ici |
| 23 Niemeier à racines | zéros certifiés : **oui pour h = 2 seulement** | `experiments/F21_niemeier/RESULT.md` | zéro certifié le plus à droite pour h = 2 : 12,436035 + 1083,4179 i (bord gauche certifié 12,4350). Pour h = 3 à 46 (17 valeurs) : **aucun candidat** de partie réelle > 12,003 pour t ≤ 1500 (recherche flottante, non exhaustive). |
| Chaîne de Fibonacci | factorisation : aucune dans le dépôt ; zéro : oui, un | `experiments/F27_fibonacci_chain/RESULT_FIBO.md`, `VERIFY.md` ; ligne F27 de `RESULTS_LOG.md` | « X (B proposé pour le zéro) », vérification V1 partielle |

Contrôle de la consigne refait après complément : aucune ligne n'a à la fois « produit eulérien : oui » et
« zéros au-delà certifiés : oui ». Les deux factorisations présentes en Lean sont **conditionnelles** à une
identité classique posée en hypothèse : « produit eulérien : oui » y repose sur la littérature, pas sur le noyau.
