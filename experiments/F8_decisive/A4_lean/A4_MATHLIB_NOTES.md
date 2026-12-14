# A4 R1: Poisson / theta statements in the pinned Mathlib (d13f23b723b8a846827a245b89c10fc7d3f11612)

All statements copied from the source tree at `lean-env/qfenv/.lake/packages/mathlib` (path:line). [Tier L, Mathlib]

1. `Real.tsum_eq_tsum_fourier` (Mathlib/Analysis/Fourier/PoissonSummation.lean:102), most general 1D Poisson:
   for `f : C(ℝ, ℂ)` with locally-uniform summability of translates `h_norm` and `Summable (fun n : ℤ => 𝓕 f n)`,
   `∑' n : ℤ, f (x + n) = ∑' n : ℤ, 𝓕 f n * fourier n (x : UnitAddCircle)`.
2. `Real.tsum_eq_tsum_fourier_of_rpow_decay_of_summable` (:194) and `Real.tsum_eq_tsum_fourier_of_rpow_decay` (:205):
   same conclusion under `f = O(|x|^(-b))`, `b > 1`, plus summable / decaying `𝓕 f`.
3. `SchwartzMap.tsum_eq_tsum_fourier` (:219, section Schwartz): `(f : 𝓢(ℝ, ℂ)) (x : ℝ)`,
   `∑' n : ℤ, f (x + n) = ∑' n : ℤ, 𝓕 f n * fourier n (x : UnitAddCircle)`.
4. `Complex.tsum_exp_neg_quadratic` (Mathlib/Analysis/SpecialFunctions/Gaussian/PoissonSummation.lean:86):
   `{a : ℂ} (ha : 0 < a.re) (b : ℂ) : (∑' n : ℤ, cexp (-π * a * n ^ 2 + 2 * π * b * n)) =
      1 / a ^ (1 / 2 : ℂ) * ∑' n : ℤ, cexp (-π / a * (n + I * b) ^ 2)`.
   This is the shifted/twisted 1D theta transformation; it is the only analytic input used by `Poisson2.lean`.
5. `Complex.tsum_exp_neg_mul_int_sq` (:117), `Real.tsum_exp_neg_mul_int_sq` (:122): the case `b = 0`
   (`Real` version: `∑' n, exp (-π a n²) = 1 / a^(1/2:ℝ) * ∑' n, exp (-π / a n²)`).
6. `jacobiTheta₂_functional_equation` (Mathlib/NumberTheory/ModularForms/JacobiTheta/TwoVariable.lean:465):
   `(z τ : ℂ) : jacobiTheta₂ z τ = 1 / (-I * τ) ^ (1 / 2 : ℂ) * cexp (-π * I * z ^ 2 / τ) * jacobiTheta₂ (z / τ) (-1 / τ)`.
   Not used (item 4 is the same content in a more convenient normalisation).
7. `jacobiTheta₂_term n z τ = cexp (2 * π * I * n * z + π * I * n ^ 2 * τ)` (:45),
   `norm_jacobiTheta₂_term` (:75): `‖jacobiTheta₂_term n z τ‖ = rexp (-π * n ^ 2 * τ.im - 2 * π * n * z.im)`,
   `summable_jacobiTheta₂_term_iff` (:123): `Summable (jacobiTheta₂_term · z τ) ↔ 0 < im τ`.
   Used for summability of shifted 1D Gaussians.
8. Multidimensional Fourier series on the torus: `hasSum_mFourier_series_apply_of_summable`
   (Mathlib/Analysis/Fourier/AddCircleMulti.lean:329). Not used here.
9. No multidimensional Poisson summation (ℤ^d or `ZLattice`) found in this Mathlib (grep for `tsum_eq_tsum_fourier`
   returns only the 1D statements above).
Upstream (openai-math-src) has the unshifted rank-2 transform only for the triangular form `m²+mn+n²`
(`OAI/Analysis/Triangular/Energy/Theta.lean`, `theta_transform`), and its Schwartz functions are
integrals over a compact spectrum of complex Gaussians `exp(-π c ‖x‖²)`, `Re c > 0` (`LatticePoisson.lean`,
`atomFunction`, `scalar_lattice_poisson`).

## Re-verification against the pinned tree (2026-12-14, Mathlib d13f23b7)
Checked by `grep -n` in `lean-env/qfenv/.lake/packages/mathlib`: items 1, 2, 4, 5, 6, 7, 8 have the line numbers given above
(102, 194, 205, 86, 117, 122, 465, 45, 75, 123, 329). **Corrected**: item 3 is at :219 (not :229). The module docstring of
`PoissonSummation.lean` (lines 26-28) still cites the old names `Real.tsum_eq_tsum_fourierIntegral_of_rpow_decay` and
`SchwartzMap.tsum_eq_tsum_fourierIntegral`; the declarations are `Real.tsum_eq_tsum_fourier_of_rpow_decay` and
`SchwartzMap.tsum_eq_tsum_fourier` (stale docstring only). Item 9 re-confirmed: no `Z^d` / `ZLattice` Poisson in Mathlib.
Also used by `Poisson2Mix.lean`: `Complex.mul_cpow_ofReal_nonneg` (Pow/Complex.lean:189, real factors only; for `z * c` with
`c > 0` one needs `Complex.log_ofReal_mul`, see `cpow_mul_ofReal_pos`), `ContinuousLinearMap.map_tsum`,
`ContinuousMap.evalCLM`, `tsum_mul_tsum_of_summable_norm`.

## Upstream location of the lattice Poisson (corrected path)
`openai-math-src/repo/lean/OAI/Analysis/Triangular/Energy/LatticePoisson.lean` (121 lines; three other files of that name under
`NumberTheory/CubicGauss`, `NumberTheory/CubicGram`, `Analysis/PlanarPacking` are not used). `scalar_lattice_poisson (q) (t : Spectrum)`
is pointwise in `t`, origin only, triangular form only (from `TriangularUniversal.Theta.theta_transform`); `atom_lattice_poisson`
lifts it to `C(Spectrum, C)` by `ContinuousLinearMap.map_tsum` after sup-norm summability (`atomFunction_bound`). `Poisson2Mix.lean`
repeats this two-step pattern for an arbitrary Gram form and arbitrary shift.
Upstream `f_alpha` (`Schwartz/GaussianPair.lean`, `largeGaussianPair`, `Construction.actualSchwartz`, `Construction/Normalization.lean:36`) is
`Re` of `[e^{-pi h r} l_h(phase r) + e^{-pi H r} l_H(phase r) + (transformed/dual terms)] / den`, `r = b |x|^2`, where
`l_h = tailSpectral a`, `l_H = finiteSpectral a` are `C(Spectrum, C) ->L[C] C` (`Schwartz/InputCLM.lean`), `Spectrum = Icc (-5/6) (5/6)`
(`Schwartz/SpectralCLM.lean:9`), `atomFunction k x t = exp(-pi b (k - i t) |x|^2)` (`Schwartz/FourierCLM.lean:39`; the equality was
checked by a scratch Lean probe), and `fourier_atomFunction` (`FourierCLM.lean`) gives the transform of every atom at every `w : Plane`.
