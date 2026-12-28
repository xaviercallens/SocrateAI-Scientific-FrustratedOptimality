# lean/Harmonic — partiels qui battent, intervalles, octaves (19 déc. 2026)
Producteur : Claude (Sonnet 5.5). Non vérifié par un tiers ; aucun tier posé. Compilation : `VMEM_KB=40000000 bash lean/lc_leech.sh lean/Harmonic/TwoLayer.lean`
(le plafond mémoire par défaut de 16 Go fait échouer `decide +kernel` : « failed to create thread »). rc 0, 21 s, axiomes standard seulement, aucun `sorry`.

Théorèmes (`TwoLayer.lean`), tous sur le JOUET à deux couches, pas sur une fonction zêta de cristal :
- `two_layer_zero_iff` : pour a₁a₂ < 0, a₁n₁^(-s) + a₂n₂^(-s) = 0 ⇔ s = σ₀ + 2πik/log(n₂/n₁), σ₀ = log(-a₂/a₁)/log(n₂/n₁). Les zéros sont des battements exacts.
- `two_layer_zero_iff_same` : a₁a₂ > 0 : mêmes zéros décalés d'un demi-battement, t = 2π(k+½)/log(n₂/n₁).
- `beat_spacing` : si s est un zéro, s + 2πi/log(n₂/n₁) en est un (période d'un battement).
- `local_factor_zero_iff` : 1 − p^(1−s) = 0 ⇔ s = 1 + 2πik/log p : le cas EXACT (damier, triangulaire 2D, après factorisation) : harmoniques de p sur Re s = 1. La factorisation elle-même n'est pas dans Lean.
- `octave_add_fifth` (log 2 + log 3/2 = log 3), `pythagorean_comma` ((3/2)^12 ≠ 2^7), `no_pow_three_eq_pow_two`, `octave_periods_incommensurable` : T₂ = 2π/log 2 et T₃ = 2π/log 3 sont incommensurables (k₁T₂ ≠ k₂T₃).
- `naclCoef_one/two/three` : les trois premières couches du sel comptées par le noyau (−6, 12, −8) ; `nacl_toy_zeros` : le jouet −6·1^(−s) + 12·2^(−s) s'annule exactement en 1 + 2πik/log 2 (l'octave).
Ce que ces théorèmes ne disent pas : où sont les zéros du vrai ζ du cristal (ils sont près de t = kT mais à Re s ≈ 1,6-1,8, pas 1 ; le jouet fixe l'espacement, pas la partie réelle), ni qu'un zéro existe : cela demande Rouché sur le reste de la série, pas dans Mathlib.

`BohrPoint.lean` (28 déc. 2026, lot PA de `prereg/PINCE`, proposé, V2 due) :
- `no_real_time` : aucun t réel ne donne 2^(−it) = −1 et 3^(−it) = 1. Parent proche de `no_pow_three_eq_pow_two` et `octave_periods_incommensurable` (`TwoLayer.lean`).
- `not_attained` : CONDITIONNEL (relèvement de Bohr `hlift` et unicité du zéro sur le tore `huniq` en hypothèses) : alors Z n'a pas de zéro sur Re s = σ. Mutants réfutés : `experiments/PINCE/PA/BohrPointMutants.lean`.

`BohrBridge.lean` (28 déc. 2026, P4 de la feuille de route Pince) : **ÉNONCÉ SEUL, rien n'est prouvé.** `Statement` est une `Prop` (zéro d'une série tordue par un point du tore de Bohr, dans le demi-plan de convergence absolue ⇒ zéros de la série non tordue de parties réelles aussi proches qu'on veut, à hauteur arbitraire), avec deux mutants énoncés (`MutantNoConvergence`, `MutantNotMultiplicative`). Figé pour relecture par Xav avant toute preuve.
