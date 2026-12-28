# program.md — boucle autoresearch

## Principe

- **Fichier modifiable** : une preuve ou un script par branche `exp/<id>`.
- **Fichiers figés** : énoncés Lean (`lean/FrustratedOptimality/*.lean`, côté énoncés) et
  critères ci-dessous.
- **Métrique** : nombre d'échelons clos (Tier A sans `sorry`, ou Tier B avec certificat
  archivé), vérifiés par un second agent.
- **Budget** : 30 min d'agent par expérience. Garder si la métrique monte, sinon
  `git reset` et noter la raison dans `LL.md`.
- **Arrêt** : 5 expériences sans progrès sur une branche → branche gelée, budget
  réalloué.

## Échelons et budget (3 jours, ~20 expériences)

| id | Échelon | Tier visé | Critère de succès | Budget |
|---|---|---|---|---|
| F1 | Zéros de la zêta de Leech avec Re s > 12 | B | **FAIT** — 3 zéros certifiés (voir `experiments/F1_leech_zeros`) | 0 |
| F1-bis | Étendre la recherche à t ≤ 200 et estimer sup Re ρ | B | certificat Arb pour chaque zéro trouvé | 2 |
| F1-rev | Revue de littérature : ce résultat est-il déjà connu ? | L | liste des articles post-2007 lus, verdict | 1 — revue partielle faite, voir `literature/F1_revue.md` ; verdict humain en attente |
| D5 | Fermer `D5_riesz_zeros_on_one_line` | A (cond. RH+GRH) | `lake build` vert | 2 |
| D6 | Fermer `D6_e8_zeros_on_two_lines` | A (cond. RH) | idem | 2 |
| S1 | `rA2_eq_six_sum_divisors` (Dirichlet sur ℤ[ω]) | A | idem ; contrôle `decide` n ≤ 50 | 6 |
| S2 | `a2Energy_hasSum` | A | idem | 3 |
| U-inv | U2/U4 déjà connus ? (openai/math, CKMRV §7) | L | verdict écrit | 2 |
| U1 | Montgomery 1988 en Lean (démarrage) | A | lemmes de réduction de formes | 5 |

## Hypothèses en attente de la publication d'Alpöge (« bonne définition »)

Budget réduit, 1 jour au plus : formaliser Stepanov–Bombieri sur F_q[X]
(`LadderE1.lean`, S1–S7) et la spécification `MultiplicityEngine` (E2). Dès que la
définition des « chtoucas absolus » est publiée, arrêt et lecture de la définition
avec E2 comme grille.

Le but, les échelons à jour et la boucle de travail sont dans `program/GOAL.md` et `program/LOOP.md`.

## Pré-enregistrement

F5 (préenregistré le 2026-12-14, tag `prereg/F5`) : scan Rust 12,1 ≤ Re s ≤ 13,5, 0 < Im s ≤ 1000 ; succès = chaque zéro trouvé a un certificat Arb (carré de demi-côté ≤ 0,01, enroulement 1) ; aucune conclusion sur sup Re ρ ni sur l'exhaustivité ; arrêt si un seul zéro échoue à la certification (le noter dans LL.md).

F3 (préenregistré le 2026-12-14, tag `prereg/F3`) : comparer σ_Leech/24 à la loi limite de σ_L/n pour un réseau aléatoire (Strömbergsson–Södergren, Thm 1 : σ{T_j} racine de T_1^{-2σ} = Σ_{j≥2} T_j^{-2σ}, T_j processus de Poisson d'intensité 1/2), par simulation (graine fixée) ; succès = un tableau de quantiles et le rang de Leech, avec les hypothèses du lemme 1 (indépendance des exposants) discutées ; le résultat est Tier C (n = 24 fini, limite n → ∞) ; aucune promotion.

F6x (préenregistré le 2026-12-14, tag `prereg/F6x`, exploratoire, Tier C) : estimer sup Re ρ de Leech par le tore de Kronecker. Pour σ ∈ {12,70 ; 12,80 ; … ; 13,40}, minimiser |H_N(σ,θ)| = |Σ_{n≤400} a(n) n^{-σ} e^{iΣ_p v_p(n) θ_p}| sur θ ∈ ℝ^{78} (200 départs aléatoires, graine fixée) et comparer au reste exact R_N(σ) = Σ_{n>400} a(n) n^{-σ} (calculé via Z(σ), les a(n) étant positifs). Contrôle obligatoire : à σ = 12,696 le minimum trouvé doit être ≤ R_N (un zéro certifié existe à cette abscisse) ; sinon le test est faux et on s'arrête. Résultat : σ_K = plus grand σ où min trouvé ≤ R_N ; il estime sup Re ρ par le bas (l'optimisation ne donne que des majorants du minimum), ne certifie rien, aucune promotion.

F49 (préenregistré le 2026-12-27, tag `prereg/F49`, témoin, aucun palier posé) : somme alternée de Z⁶, dont le supremum σ* des parties réelles des zéros est la racine de M(σ) = 4 (proposition de palier C, `experiments/F49_z6_temoin/PROPOSITION.md`). Prédictions P1–P5 et contrôles C1–C4 dans `experiments/F49_z6_temoin/PREREG.md` : contre-vérification Arb de σ* et de deux zéros, zéros certifiés aux hauteurs alignées (partie réelle maximale dans [3,40 ; 3,4714], aucune ≥ 3,47141), perte du pipeline du tore à M = 13 (σ_c ∈ {3,75 ; 3,80}). **Résultat (2026-12-27, `experiments/F49_z6_temoin/RESULT.md`, aucun palier posé, V2 due)** : P1, P2, P3 tenues (σ* ∈ [3,4714099284605 ; 3,4714099284611] ; 12 zéros certifiés sur 12, le plus à droite à 3,4324) ; P4 MANQUÉE par une erreur du producteur (estimation faite sans les options enregistrées) ; avec l'addendum 1 (tag `prereg/F49-a1`), le pipeline certifie jusqu'à la bande centrée en 3,65 : perte mesurée 0,18 pour cette somme et ces réglages ; contrôles C3, C4 et P5 tenus ; sondes M = 19 non faites.

Avant de lancer une expérience : remplir la ligne du tableau, commiter, taguer
`prereg/<id>`. Une métrique changée après coup doit être déclarée dans `LL.md`.
