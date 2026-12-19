# RESULTS_LOG.md — journal des résultats (le plus récent en haut)

Règle : une entrée par résultat, ajoutée dans le même commit que le résultat. Colonnes : date, identifiant, ce qui a été établi, **statut** (tier proposé, jamais posé par le producteur ; X = flottant, B = Arb/exact, C = main, A = Lean), **vérification** (V1 = premier filtre, même famille de modèles ; V2 = autre famille, due tant que non faite ; H = humain), tag ou commit, reproduction. « Retiré » = résultat invalidé par une vérification, laissé visible. Rien ici n'est relu par des pairs.

| Date | ID | Résultat | Statut | Vérification | Tag / commit | Reproduire |
|---|---|---|---|---|---|---|
| 2026-12-19 | F32 | Demi-plans sans zéro par dominance de la première couche, Arb : NaCl 2,29 ; col 2,531 ; pent2 2,9175 ; tri3 1,9635 ; pent 1,847 ; CsCl 2,363 ; blende 2,2065 (premier essai sans verdict, addendum post hoc) | B proposé | V1 due | `prereg/F32`, `prereg/F32-a1` | `experiments/F32_dominance/RESULT.md` |
| 2026-12-19 | F31 | Exploration : minimum de \|Z\| sur le tore de Bohr comme critère d'existence des zéros rebelles (σ_B) ; sept matériaux, en cours | X, exploratoire | aucune | — | `experiments/F31_existence/bohr.py` |
| 2026-12-19 | F30 | Quatre zéros de l'ordre à cinq états `pent2` certifiés par Rouché (t = 3,8895 ; 13,2362 ; 14,9742 ; 21,2567) | B proposé | V1 due | `prereg/F30` eede6a7, 5fea838 | `experiments/F30_pent2_cert/RESULT.md` |
| 2026-12-19 | F29 | Test hors échantillon préenregistré de la règle « deux premières couches » : tient pour NaCl et `pent2`, absence tient pour `tri3`/`pent`, test décisif sur `col` échoué | X | V1 : accept_with_notes (fenêtre σ corrigée) | `prereg/F29` e6c4942, 90117b3 | `experiments/F29_harmonic_holdout/` |
| 2026-12-19 | F28 | Documents Harmonie 1 à 3 intégrés sans modification, rejeu (analyse.py livré = test faible), revue | X | V1 : accept_with_notes | 1f260ac | `experiments/F28_harmonie_octave/` |
| 2026-12-19 | Harmonic.TwoLayer | 12 théorèmes Lean sur le jouet à deux partiels, facteur local 1−p^(1−s), incommensurabilité 2π/log 2 et 2π/log 3 ; rc 0, axiomes standard | A proposé (jouet seulement) | V1 : accept_with_notes ; V2 due | bc10f51 | `bash repro/lean_certify.sh` |
| 2026-12-19 | v3.12.0 | Release et Zenodo 10.5281/zenodo.25409060 | — | — | `v3.12.0` 3879030 | — |
| 2026-12-18/19 | F22c-cert | Premiers zéros de la blende et de CsCl certifiés (premier essai retiré : borne de queue et majorant faux) | B proposé | V1 : accept_with_notes | `prereg/F22c-cert` 9895c88, `prereg/F22c-cert-a1` aaf100d | `experiments/F22c_crystals_why/` |
| 2026-12-18/19 | ArgBound | `OnePrime`, `Criterion`, `TailInt`, `Q5` : critère de l'argument ; `q5_ne_zero` (hypothèse arcsin explicite) | A proposé | V2 due | 99902f4, f8e5c46, 79d2541 | `bash repro/lean_certify.sh` |
| 2026-12-18 | F27 | Zéro de la chaîne de Fibonacci rejoué à l'identique | X (B proposé pour le zéro) | V1 partielle | voir `experiments/F27_fibonacci_chain/VERIFY.md` | idem |
| 2026-12-18 | F22b | Trois zéros de NaCl et du diamant certifiés | B (LL-21, délégation) | V1 : accept_with_notes | v3.10.0 dc4ca19 | `experiments/F22b_crystal_zeros/` |
| 2026-12-18 | F18b–F18e | Demi-plan sans zéro Re s ≥ 1,1323 pour la fonction q = 5 (mains C, Arb B) | B/C (LL-21) | V1 ; V2 due | `prereg/F18-*` | `experiments/F18_beyond_lattices/` |

Entrées plus anciennes : `LL.md`, `experiments/*/RESULT.md`, tableau du README.
