# A4 log — rank-2 Poisson in Lean (autoresearch, one change per iteration)

Metric: highest rung of the goal ladder (R1..R4) reached with sorry-free proofs, standard axioms only
(secondary: number of sorry-free lemmas toward the target). Compiler: Lean 4.34.1, Mathlib d13f23b7, cores 2,3.

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| I1 | R1: locate 1D Poisson / theta statements in pinned Mathlib and upstream | R0 | R1 | keep | `A4_MATHLIB_NOTES.md`; key input `Complex.tsum_exp_neg_quadratic` (complex `a`, complex linear term) |
| I2 | R2 (recovered from crashed run, re-verified): first compile of `Poisson2.lean` as found | R1 | R1 | discard as-is | 1 error `No goals` at the end of `hH` (superfluous `ring` after `congr 1`) + unused-simp-arg lint; recompiled 52 s |
| I3 | remove the superfluous `ring`, drop unused `zero_mul`, append `#print axioms` | R1 | R2 | keep | `tsum_shift_twist`, `summable_qf`, `poisson2_gauss` compile, axioms [propext, Classical.choice, Quot.sound] |
| I4 | positive control: `S1`, `T2`, `T2_eq_sq` (rank-2 sum = square of 1D sum, via `tsum_mul_tsum_of_summable_norm`); first try had 3 errors (`simpa`, cast lemma, `tsum_prod'` unknown) | R2 | R2 | keep (after fixes) | `T2_eq_sq` compiles with no sorry |
| I5 | instance `T2_inversion` of `poisson2_gauss` at `Q = x²+y²`, `s = 0`, `z = t`: `T2 t = (1/t) T2 (1/t)`; cpow constants `(t^(1/2))² = t` | R2 | R2 | keep | needed 3 compile rounds (cast `↑(1:ℝ)`, `qf` unfolding, `mul_div_cancel_left₀`) |
| I6 | independent route `T2_inversion_1D` from Mathlib `Real.tsum_exp_neg_mul_int_sq` squared | R2 | R2 | keep | agrees with I5: the constants of `poisson2_gauss` are right at the identity form |
| I7 | negative control `T2_inversion_without_factor_false : T2 4 ≠ T2 (1/4)` | R2 | R2 | keep | shows the normalisation factor is not vacuous; all axioms standard, 0 sorry |
| I8 | R3 assessment (no code): Poisson on ℤ² for Schwartz functions on ℝ² via iterated 1D `SchwartzMap.tsum_eq_tsum_fourier` | R2 | R2 | stop | needs partial Fourier transform of a Schwartz function on `EuclideanSpace ℝ (Fin 2)` to be again Schwartz in the other variable, plus Fubini on `ℤ×ℤ`; Mathlib d13f23b7 has no `ℝ²` Schwartz partial-Fourier API; estimated 500-900 lines (TODO_POISSON.md), not attempted in this run; no code written |

Final state: **R2 reached**, `lean/Triangular/Poisson2.lean` compiles, 0 sorry, standard axioms only. R3 and R4 not reached.

## R4: what is missing for `DeficitIdentity` (analysis, Tier L statements not verified here)
`DeficitIdentity L v α f T` is the identity (14) of arXiv:2611.06278 for a Schwartz minorant `f_t` that is NOT a Gaussian.
`poisson2_gauss` covers only Gaussian test functions on `ℤ²`. Missing inputs:
1. R3: rank-2 Poisson for general Schwartz `f` (the identity (14) uses Poisson for `f_t`, with `f̂_t ≥ 0`).
2. Transport from `ℤ²` to a general lattice `L : Submodule ℤ Plane` (basis from `ZLattice.basis`, Gram matrix as `qf a b d`,
   factor `1/covol`, dual lattice) and to the shifted cosets `v i - v j + L`.
3. The identity `f̂_t(0) - f_t(0) = E_t(Λ₂)` (their (10)) and the algebra giving `T = (1/N²) Σ_{ξ≠0} f̂_t(ξ) |S(ξ)|²`.
Only for the special case `f = G_α` (Gaussian) would `poisson2_gauss` plus item 2 suffice, but then the deficit terms vanish
and the identity carries no separation information (see the negative control in `PeriodicDeficit.lean`).

## Round 2 (2026-12-14): Gaussian-mixture route, file `lean/Triangular/Poisson2Mix.lean`
Metric: highest rung among R3m (shifted Gaussian-superposition Poisson on a rank-2 lattice coset, Gram coordinates, arbitrary
C-linear functional), R3 (general Schwartz), R4 (`DeficitIdentity`). `Poisson2.olean` and `Poisson2Mix.olean` were written to
`tri-olean-out` (needed for the import; no existing source file was touched). Log: `verification/D8a/Poisson2Mix.log`.

| id | single change | before | after | keep/discard | note |
|---|---|---|---|---|---|
| J1 | assessment (no code): upstream `f_alpha` is `Re` of a sum of images under `C(Spectrum,C) ->L[C] C` of complex Gaussian atoms `exp(-pi z(t)\|x\|^2)`, `Re z > 0`, `t in [-5/6,5/6]` | R2 | R2 | keep | no Fubini/integral exchange needed: `ContinuousLinearMap.map_tsum` suffices once sup-norm summability holds |
| J2 | re-verify `A4_MATHLIB_NOTES.md` against the pinned tree; compile `Poisson2.lean` to an olean | R2 | R2 | keep | one line number fixed (:219); upstream path corrected; 24 s |
| J3 | non-identity control `D2 a d t` (`Q = a x^2 + d y^2`): `D2_eq_prod`, `D2_inversion_1D` (Mathlib 1D twice), `D2_inversion` (from `poisson2_gauss`, `b = 0`), same RHS | R2 | R2 | keep | compiled after one `field_simp` fix; `diag_factor`: `(td)^(1/2) (ta)^(1/2) = t sqrt(ad)` |
| J4 | negative control `D2_inversion_without_factor_false : D2 1 4 1 != S1(1) S1(1/4)` | R2 | R2 | keep | first try: `push_cast` rewrote `1/(1*1)` inside `S1`, `linear_combination` failed; fixed with `simp only [ofReal_div, ...]` |
| J5 | Banach-space atoms `atomC`, `dualC : Z^2 -> C(X,C)`, `summable_atomC`, `summable_dualC` (sup-norm bounds, `exists_pos_lower` on compact `X`), `continuous_Kfac` | R2 | R2 | keep | 3 rounds (shadowed `this`; `norm_mul` rewriting) |
| J6 | `mix_poisson2_cm`, `mix_poisson2` (any CLM `Lambda`) | R2 | R3m (index form) | keep | first attempt timed out in `change`; replaced by rfl lemmas `atomC_apply`, `dualC_apply` |
| J7 | `Kfac_eq : K(z) = 1/(z sqrt D)` via `cpow_mul_ofReal_pos` | R3m | R3m | keep | 4 rounds (`ofReal_log`, `cpow_eq_zero_iff` shape) |
| J8 | Gram bridge: `norm_sq_comb`, `dualVec`, `norm_sq_dualVec`, `inner_dualVec`, `lattice_gauss_poisson`, `atomC_apply_norm`, `dualC_apply_norm`, `mix_lattice_poisson` | R3m | **R3m (vector form)** | keep | `sum_p exp(-pi z \|c+lambda_p\|^2) = 1/(z sqrt D) sum_p exp(-pi \|xi_p\|^2/z + 2 pi i <xi_p,c>)`, `xi_p` the explicit dual basis; fixed by introducing `D` with `set` before `field_simp` |
| J9 | feasibility probe (scratch file, moved out of the repo): upstream `atomFunction k x t = exp(-pi (b(k - i t)) \|x\|^2)` against `Poisson2Mix` | R3m | R3m | keep (no file) | importing upstream `Schwartz` costs about 56 s |

Final state: **R3m reached** (sorry-free, standard axioms): Poisson for every Gaussian superposition (continuous linear
functional of Gaussian atoms with complex parameter) on any rank-2 lattice coset in Gram coordinates. R3 (general Schwartz) not
attempted; R4 (`DeficitIdentity`) NOT discharged.
Residual gaps to R4 by this route: (a) instantiate `X = Spectrum`, `z(t) = b(k - i t)`, `Lambda = tailSpectral a` / `finiteSpectral a`
for the pieces of upstream `f_alpha`, drop `Re` by `inputComplex_real`; dual side from `fourier_atomFunction` / `dualAtom_gaussian`;
(b) `ZLattice` basis `e1, e2` of `L` in `Plane`: `D = covol^2` (Mathlib `ZLattice.covolume` vs Gram determinant) and `L*` = `{xi_p}`;
(c) transport `Z x Z` sums to the `PairIdx L v` coset sums and the algebra `T = (1/N^2) sum f^(xi) |S(xi)|^2`; (d) `FirstShellStrict`
and `h_pack` stay hypotheses. The route avoids the Schwartz partial-Fourier development.

## Round 3 (2026-12-14): attack order on the R4 gaps (written BEFORE the work)
Files (new only): `lean/Triangular/Poisson2Lat.lean`, then `Poisson2Coset.lean`, then `Poisson2Inst.lean`.
Order and reason (shortest path to `DeficitIdentity`):
1. gap (b) first: `ZLattice.basis` of `L` -> `D = covolume^2` and `L* = {xi_p}`, `Z x Z ~ L`. Cheap (no upstream import, imports only Mathlib
   + `Poisson2Mix` + `PeriodicConfig`), and every later step (coset sums over `PairIdx L v`, the `1/covol` factor `1/N`, dual lattice sums)
   needs exactly these three facts. Pure linear algebra on `EuclideanSpace R (Fin 2)`, reuses the `covolume_latticeA` pattern.
2. gap (c): re-index `PairIdx L v` coset sums as `Z x Z` sums via the basis equivalence, and the algebra of (14). Needs only (b) and `mix_lattice_poisson`.
3. gap (a) last: instantiate `X = Spectrum` for the real `f_alpha`; most expensive (upstream import 56 s per compile) and it is a pure
   specialisation of `mix_lattice_poisson`, so it is safe to postpone; it is also the place where the real obstruction (identifying the
   upstream definition of `f_alpha`/`T`) lives.

| id | single change | before | after | keep/discard | note |
|---|---|---|---|---|---|
| K1 | `Poisson2Lat.lean` (gap b): `gram_coord`, `covolume_eq_abs_det`, `gram_eq_covolume_sq` (`D = covol^2` for any `Basis (Fin 2) Z L`), `gram_pos`, `norm_sq_pos`, `latCoord : Z x Z ~ L`, `tsum_lattice_eq`, `summable_lattice_iff`, `dualVec_injective`, `mem_dual_iff` (`xi in L*` iff `xi = dualVec p`) | R3m | R3m + gap (b) closed | keep | compiled in 3 rounds (`volume` namespace, `rw` motive on a subtype element: fixed by quantifying over `l' : L`); 38 s; axioms standard |
| K2 | `Poisson2Coset.lean` (gap c): `sum_pair_exp` (`sum_{i,j} e^{2 pi i <xi, v_i - v_j>} = normSq S(xi)`), `summable_all`, `tsum_pairIdx_add` (`sum'_{PairIdx} f(disp) + n f(0) = sum_{i,j} sum'_l f(v_i-v_j+l)`, uses `hv`), defs `xi`, `Sfac`, `Tpaper`, `ShiftedPoisson`, `deficit_core` | R3m | gap (c) closed modulo `ShiftedPoisson` | keep | many rounds (timeouts from `set`/defeq on subtype; fixed with opaque `obtain` + `Equiv.subtypeEquivRight`; off-by-one `sed` that overwrote a line); axioms standard |
| K3 | `Poisson2Def.lean`: `deficit_identity_of_poisson` : `ShiftedPoisson L b f fh` + `hv` + `covol L = n` + `EA alpha = fh 0 - f 0` => `DeficitIdentity L v alpha f (Tpaper L v b fh)` and summability of the deficit terms | | | keep | compiled first try; this is the exact statement of `PeriodicDeficit.DeficitIdentity` with `T = (1/n^2) sum_{p != 0} fh(xi_p) normSq S(xi_p)` |
| K4 | `Poisson2Inst.lean` (gap a, generic part): `atomX`, `dualX`, `exists_coords`, `lattice_poisson_clm` (complex Poisson on `L` for `F(x) = Lambda(u e^{-pi z |x|^2})`, any `c`, with both summabilities), `shiftedPoisson_of_clm` (bridge to `ShiftedPoisson` when `Lambda(atom_x) = f(x)`, `Lambda(dual_xi) = fh(xi)` as real casts), `shiftedPoisson_gauss` (control: plain Gaussian, `X = Unit`) | | | keep | 5 rounds; axioms standard |

Round 3 final state: R3m + gaps (b) and (c) closed; gap (a) closed only in its generic form (no upstream import was made).
`DeficitIdentity` for the real `fAlpha` is NOT discharged. What is missing is exactly `ShiftedPoisson L b (fAlpha a ha) (second a ha)`
(then `deficit_identity_of_poisson` applies, with `hA` from the already proved `EA_eq_sharp_value`). Obstacles, in order of size:
(i) outputComplex a is not of the form `Lambda(atom)`: upstream gives `pairComplex a1 a2 = inputComplex a1 + outputComplex a2` (real: `pairComplex_eq`),
and Poisson for `inputComplex a1` fits `lattice_poisson_clm` (X = Spectrum, z t = b(h - i t) resp. b(H - i t), u = 1, sum of two CLM terms,
dual side from `fourier_atomFunction`/`transformed_spectral_wave`), but the `outputComplex a2` half needs Poisson on the dual lattice `L*`
(apply `lattice_poisson_clm` to `L*` with the dual basis, covol(L*) = 1/covol(L), and re-read at `L`); (ii) the case alpha < 1 (`reciprocalGaussianPair`:
`G_alpha - alpha^-1 * second'`, needs linearity of `ShiftedPoisson` and `shiftedPoisson_gauss`); (iii) summability clauses for the real Schwartz `f`, `f^`
over `L`-cosets and over `L*` (Schwartz decay + `ZLattice.summable_norm_rpow`); (iv) `FirstShellStrict`, `h_pack` stay hypotheses.
