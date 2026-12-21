# lean/CERTIFICATION.md — état de la certification Lean des tours du 18-19 décembre 2026

Épingle : Lean v4.34.0-rc2, Mathlib 85e3a25e00. Rejouer tout : `bash repro/lean_certify.sh` (environ 3 minutes, un build à la fois ; il refuse `sorry`, `admit`, `native_decide`, `axiom`, et tout axiome autre que `propext`, `Classical.choice`, `Quot.sound`). Les fichiers qui utilisent `decide +kernel` demandent `VMEM_KB=40000000` (le plafond par défaut de 16 Go fait échouer la création d'un fil).
« Certifié » ici = compilé, axiomes standard, énoncés relus par le producteur ; **aucun** n'a encore été vérifié par une autre famille de modèles (V2 due, Gemini), et aucun tier n'est posé par le producteur.

| Fichier | Contenu | Hypothèses explicites | V1 (même famille) | V2 (autre famille) |
|---|---|---|---|---|
| `experiments/F18_beyond_lattices/lean/ArgCriterion.lean` | 6 théorèmes : critère d'argument et de fonction d'appui (noyau logique) | bornes termes à terme | accept (F18d/e) | due |
| `lean/ArgBound/OnePrime.lean` | \|Im Log(1 − xz)\| ≤ arcsin x | — | accept_with_notes | due |
| `lean/ArgBound/Criterion.lean` | forme en norme, facteur local de degré d, `ne_zero_of_euler_ratio` | sommabilité, inégalité arcsin | non encore | due |
| `lean/ArgBound/TailInt.lean` | queue entière Σ n^(−σ) ≤ N^(1−σ)/(σ−1) | — | non encore | due |
| `lean/ArgBound/Q5.lean` | `q5_ne_zero` : ½(1+3·5^(−s))ζ + ½L(χ₅) ≠ 0 si 1 < Re s et si l'inégalité arcsin `hA` tient | `hs : 1 < Re s` ; `hA` (arcsin sur les premiers inertes ; **non certifiée** : F18 certifie la version arctan ; `hA` fausse aux seuils de F18, vraie à partir de Re s ≈ 1,1504 ; R9). **`q5_ne_zero_arctan`** (ajouté le 20 déc.) : même conclusion sous la version arctan, celle que F18b certifie en Arb (Re s ≥ 1,136) ; fausse aux seuils de F18c/F18e (R10) | non encore | due |
| `lean/Harmonic/TwoLayer.lean` | 12 théorèmes sur le jouet à deux partiels, facteur local, intervalles | portent sur le jouet, pas sur les zêtas de cristaux | accept_with_notes | due |
| `lean/Harmonic/Checkerboard.lean` | `checkerboard_factorisation` (Re s>1), `c_eq`, `g_two_mul`, `L_g`, `alt_g` ; compilé rc 0, axiomes standard | `jacobi` : r₂(n)=4Σχ₄(d), absent de Mathlib, hypothèse explicite | non encore | due |
| `lean/Harmonic/Triangular.lean` | `triangular_factorisation` : LSeries r s = 6 ζ(s) L(χ₃,s), Re s>1 | `eisenstein` (r(n)=6Σχ₃(d)), hypothèse ; χ₃ défini localement, non relié à Mathlib ; boîte `sols` justifiée en commentaire seulement | non encore | due |
| `lean/Harmonic/InfiniteZeros.lean` | `analytic_of_summable`, `infinite_zeros_generic`, `crystal_summable`, `crystal_infinitely_many_zeros` (zéros d'abscisse proche de Re z₀, hauteurs non bornées) ; importe `FrustratedOptimality.LeechM4` | majorant g de r₃ sommable pour σ>3/2 (non prouvé), zéro certifié z₀, point w non nul ; densité relative non prouvée | non encore | due |
| `lean/Harmonic/R3Summable.lean` | `r3_LSeriesSummable` (σ>3/2, sans hypothèse ; via `ZLattice.summable_norm_rpow`), `crystal_infinitely_many_zeros_r3` | restent : ‖f n‖ ≤ r₃(n), zéro certifié z₀, point w | non encore | due |
| `lean/Harmonic/RelativeDensity.lean` | `exists_height_near_one_window`, `LSeries_zeros_relatively_dense` (zéros d'abscisse proche de Re z₀ dans toute fenêtre [T, T+L]), version Leech ; importe `FrustratedOptimality.LeechM4` | zéro z₀, point w, sommabilité ; L non explicite, pas de comptage | non encore | due |
| `lean/Harmonic/CrystalDensity.lean` | `crystal_zeros_relatively_dense_r3` : R3Summable + RelativeDensity assemblés (seulement l'assemblage) | ‖f n‖ ≤ r₃(n), zéro z₀ certifié, point w ; L non explicite | non encore | due |
| `lean/Harmonic/Chi3Mathlib.lean` | χ₃ = caractère quadratique de ZMod 3 de Mathlib ; `triangular_factorisation_LFunction` (ζ·`DirichletCharacter.LFunction`) | hypothèse d'Eisenstein explicite | non encore | due |
| `lean/Harmonic/ZeroCount.lean` | borne inférieure linéaire c·T du nombre de zéros distincts dans la bande, version cristaux (r₃) | mêmes entrées que CrystalDensity ; zéros « poubelle » si la bande sort du demi-plan de sommabilité (petit ε seulement) | non encore | due |
| `lean/Harmonic/ZeroUpperBound.lean` | `LSeries_zero_count_le` : borne de Jensen (Mathlib `AnalyticOnNhd.sum_divisor_le`) sur le nombre de zéros avec multiplicité dans un disque | LSeries f c ≠ 0, majorant sommable ; comptage avec multiplicité | non encore | due |
| `lean/Harmonic/ZeroCountTwoSided.lean` | domination du terme n=1 ; borne de Jensen uniforme en hauteur (≤ C zéros distincts par tranche de hauteur 1) ; `crystal_zeros_two_sided_r3` : c₁·T ≤ N(T) ≤ c₂·T dans la bande |Re s − Re z₀| < ε | f 1 ≠ 0, ‖f n‖ ≤ r₃(n), zéro z₀ et point w certifiés, 3/2 < Re z₀ − ε (bande dans le demi-plan de sommabilité) ; zéros distincts, sans multiplicité ; T ≥ T₀ | non encore | due |

Non formalisé dans Lean : la factorisation du triangulaire, tout théorème d'existence d'un zéro (Rouché n'est pas dans Mathlib), les certificats numériques Arb (tier B, scripts Python), la queue sur les nombres premiers.

## Run of 2026-12-21 (after F42, hardened script)
`OUTDIR=/mnt/data/xdev-cache/lean_certify_F42chain bash repro/lean_certify.sh`: 16 files, **ALL OK**, rc 0, standard axioms only (propext, Classical.choice, Quot.sound). This run includes `ArgBound/Q5.lean` with `q5_ne_zero_arctan` and `abs_im_log_ratio_le_two_arctan`. Full output: `experiments/F42_smooth_torus/E1/lean_certify_output.txt`. Producer's run; a cross-family replay is owed.
