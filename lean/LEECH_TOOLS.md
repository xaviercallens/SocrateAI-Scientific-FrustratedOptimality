# LEECH_TOOLS — external tools and an optimised plan for the Leech formalisation

Written 16 Dec 2026 by a planner agent (Claude Code) from four scout reports (lattice, analysis, numerics,
literature) plus the checks listed in section 0. This file only plans. **Nothing was built**: no `lake`, no `lean`,
no script from a third-party repository was run, by the scouts or by me. "Sorry-free" always means "no `sorry`,
`axiom`, `native_decide` found by text search in the files named", never a kernel check. No tier is promoted here.
`ROADMAP_LEECH.md` and the `.lean` files were not edited; section 2 lists the roadmap rows that are out of date.

All session counts in the "new" columns are **my estimates**, not measurements.

## 0. What I checked myself, and what I took from the scouts

Checked by me (reading local files, 16 Dec 2026, about 14:50 CET):

| Fact | Where I read it | Result |
|---|---|---|
| TauCeti clone is at `b1f62893dc0edf54f08fcd82ee0a71ad9ed3fd70`, Lean `v4.37.0-rc2`, Mathlib `a7bad5ae42e320dcf36ebf887120108d5239c727`, Apache-2.0 | `/mnt/data/xdev-cache/leech-scout/TauCetiProject_TauCeti/{lean-toolchain,lake-manifest.json,LICENSE}` | as reported |
| Statement of `representationNumber_leechLattice_two_mul` | `TauCeti/NumberTheory/ModularForms/ThetaSeries/Leech.lean:101` (112 lines, no `sorry`/`native_decide`/`axiom` in the file) | `(leechLattice.representationNumber (2 * m) : ℂ) = 65520 / 691 * (σ 11 m - (qExpansion 1 ModularForm.discriminant).coeff m)` for `m ≠ 0` |
| `representationNumber` is a count | `TauCeti/LinearAlgebra/IntegralLattice/PosDef/RepresentationNumber.lean:80` | `(L.vectorsOfNorm n).ncard`, with `vectorsOfNorm L n = {x \| L.norm x = n}`; the docstring says it is 0 on an infinite shell (junk value, harmless for a positive definite lattice) |
| `minimum_leechLattice : leechLattice.minimum = 4` exists | `.../Rank24/Leech/Minimum.lean:215` | present |
| Names `rouche`, `rouche_symm`, `hurwitz_eventually_exists_eq_zero`, `kronecker_approximation_nat`, `denseRange_coe_add_mul_iff`, `discriminant_qExpansion_coeff_mul`, `LSeries_eulerProduct_hasProd` exist | grep in the same clone | present at the paths given in section 1 |
| teorth/IEANTN `RosserSchoenfeld.v2` is on Lean `v4.34.0-rc2`, Mathlib `71a80585ee495fc24472fd0eaffc89d94e4fd8d6` | `/mnt/data/xdev-cache/leech-scout/raw/teorth_IEANTN_Solutions_RosserSchoenfeld.v2_{lean-toolchain,lake-manifest.json}` | as reported |
| Where `Interval.logQ` lives (the literature scout's open point) | `raw/teorth_IEANTN_..._ZetaLean_IntervalExp.lean:247-251` | **resolved**: `def logQ (n k : ℕ) (q : ℚ) : Interval` and `theorem contains_logQ {n k : ℕ} {q : ℚ} (h0 : 0 < q / 2 ^ k) (h2 : q / 2 ^ k < 2) : (logQ n k q).contains (Real.log q)` are in `IntervalExp.lean`. The three files use `module` / `public import Mathlib`; 0 hits for `sorry`/`native_decide` |
| smmercuri/zeta clone at `4704234df2d97563936adcaf0b89e2f8955389f9`, Lean `v4.35.0`; azurite on Lean `v4.36.0` | `numerics/zeta`, `raw/*_lean-toolchain` | as reported |
| Local state of R1, R2, R3 | `lean/LEECH_M3_LOG.md`, `git log`, `lean/FrustratedOptimality/` | **R2 and R3 are committed** (`ae29c85`, `2e4574d`, proposed tier A, awaiting review). **R1 exists as an untracked file** `LeechEncl.lean` (650 lines, written 14:46 by another workflow): fixed-point complex balls, `expBall`, certified `log n`, and `norm_cpow_sub_le_of_checkAuto` for `n^(-(a+bi)/d)`, closed by a `Bool` check. I did not compile it and do not know whether it builds |
| Simultaneous Dirichlet approximation in Mathlib at our pin | grep in `Mathlib/NumberTheory/DiophantineApproximation/` | only the one-dimensional `Real.exists_int_int_abs_mul_sub_le`; no simultaneous version |
| Disk | `df` | `/` has 1.1 GB free; `/mnt/data` has 359 GB free |

Taken from the scouts without rechecking: every commit hash, toolchain and statement not in the table above (in
particular AxiomMath/RamanujanPetersson, PrimeNumberTheoremAnd, LeanCert, FloatLib, girving/interval,
PseudoPrimeLean, math-inc/Sphere-Packing-Lean, the TauCeti tags `v4.34.0-rc2` … `v4.36.0`, the 822-module closure
scan, published kernel timings, and all web pages).

## 1. Reusable items

Pins: ours is Lean `v4.34.0-rc2` / Mathlib `85e3a25e`. "Scan" = text search for `sorry`/`axiom`/`native_decide`.
URL prefix `gh:` = `https://github.com/`.

### 1a. Usable without moving the pin (port or copy)

| # | Item | URL @ commit | Licence | Lean / Mathlib | Evidence | What it saves |
|---|---|---|---|---|---|---|
| P1 | IEANTN `ZetaLean/{Rigor,IntervalExp,IntervalCExp}.lean`: rational intervals, `exp_lower`, `contains_logQ`, `contains_expC`, `dirichletTerm` / `contains_dirichletTerm` (box contains `(m : ℂ) ^ (-s)`, rational `s`) | `gh:teorth/IEANTN/tree/4563935db55f7193adc59793fb1e29430e635130/Solutions/RosserSchoenfeld.v2/Proof/ZetaLean` (hash added by the independent check: `main` on 16 Dec 2026) | repo Apache-2.0; the files are vendored from `gh:teal-sea/zeta-lab` (MIT, licence text in `Solutions/RosserSchoenfeld.v2/licenses/zeta-lab-MIT`). *Corrected by the independent check:* only `IntervalCExp.lean` carries an MIT header; `Rigor.lean` and `IntervalExp.lean` have no header | v4.34.0-rc2 / `71a80585` (same Lean as ours, other Mathlib commit) | 3 files read by the scout (1,089 lines); toolchain, manifest, `logQ` location and 0 `sorry`/`native_decide` rechecked by me. Not built | **Fallback and cross-check for R1** (roadmap: 3–5 sessions). Not the first choice any more, because `LeechEncl.lean` exists |
| P2 | smmercuri/zeta `Zeta/EulerMaclaurin`: `riemannZeta_eq_approximant_add_remainder`, `norm_zetaRemainder_le` (remainder ≤ first omitted term × ‖s+2M+1‖/(Re s+2M+1), Re s > −(2M+1)) | `gh:smmercuri/zeta/tree/4704234df2d97563936adcaf0b89e2f8955389f9/Zeta/EulerMaclaurin` | Apache-2.0 | v4.35.0 / `56a00585` | statements read by two scouts; scan clean; Mathlib-only imports; `module` syntax. Not built | Nothing to replace: local `LeechEM.lean` already has order 2m. Use as an **independent statement to compare the remainder constant** during the R2 review |
| P3 | smmercuri/zeta `Enclosure` + `Fast` (7,665 lines): `Real.IsNear`, `Complex.IsNear`, binary-splitting exp/log/sin/cos, proof terms checked by `Nat.beq` on literals | same repo, `/Enclosure` | Apache-2.0 | v4.35.0 / `56a00585` | read by the numerics scout; scan clean (`native_decide` only in the separate `Native` library). Not built | Design reference for R1 speed. README timing (not re-measured): 46 CPU-ms per kernel-checked zeta zero at height 10⁴. Port only if `LeechEncl` is too slow |
| P4 | azurite `RamanujanTau/{Basic,Mordell}.lean`: integer-valued τ, `ramanujanTau_hecke`, `ramanujanTau_mul` (Mordell), hand-made Hecke operator | `gh:mhogrefe/azurite/blob/1e8db4e5450258ae71167a3d1175fb5ec11654a9/Azurite/Theory/RamanujanTau/Mordell.lean` (hash added by the independent check: `main` on 16 Dec 2026) | Apache-2.0 | v4.36.0 / `fc4f59e5` | 683 lines read by the literature scout, scan clean, Mathlib-only imports; names `ramanujanTau_hecke` (l. 390), `ramanujanTau_mul` (l. 463) seen by me. Not built | τ multiplicative **at our pin** (port, scout estimate 2–3 sessions). Needed only for M6 |
| P5 | TauCeti discrete Kronecker `kronecker_approximation_nat` | `gh:TauCetiProject/TauCeti/blob/b1f62893dc0edf54f08fcd82ee0a71ad9ed3fd70/TauCeti/NumberTheory/DiophantineApproximation/Kronecker.lean` | Apache-2.0 | v4.37.0-rc2 / `a7bad5ae` | statement read by the analysis scout (174 lines + one TauCeti dependency not read); scan clean | Portable piece for M6. **Not needed for M4** on the route of section 2 |
| P6 | girving/interval `abs_bernoulliFun_le_four_mul_factorial_div_six_pow` (\|B_k(x)\| ≤ 4·k!/6^k on [0,1], every k) | `gh:girving/interval/tree/2562d37bb6a763245cc1db1862ad7a6b00af8638/Interval/EulerMaclaurin` | Apache-2.0 | v4.35.0 / `56a00585` | statement read; the library's tactics use `native_decide` (forbidden here), this lemma does not | Optional lemma for `LeechEM` (odd orders). Not needed for M3 |
| P7 | Lean core and Mathlib at our pin: core `Dyadic`, GMP literal arithmetic in the kernel, `Real.exp_bound`, `Real.cos_bound`, `Real.sin_bound`, `Real.log_two_near_10` | local toolchain and `/mnt/data/home/xavkal/lake_packages/mathlib` | Apache-2.0 | ours | grep by the numerics scout | What `LeechEncl.lean` already builds on (`decide +kernel`, no new dependency) |
| P8 | Data: LMFDB newform `1.12.a.a` (L-function label `2-1-1.1-c11-0-0`), OEIS A008408, A000594, Nebe–Sloane Leech page | `https://www.lmfdb.org/ModularForm/GL2/Q/holomorphic/1/12/a/a/`, `https://oeis.org/A008408`, `https://oeis.org/A000594`, `http://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/Leech.html` | CC BY-SA 4.0 / CC BY-NC 3.0 / none stated (site policies, not re-verified) | — | read online by the literature scout: τ(1..10), a(2..9) agree with `tau_two`, `tau_three`, `a3_small` | Cross-check only, never a proof input |

### 1b. Usable only on a newer pin (import)

| # | Item | URL @ commit | Licence | Lean / Mathlib | Evidence | What it saves |
|---|---|---|---|---|---|---|
| I1 | TauCeti Leech theta: `representationNumber_leechLattice_two_mul`, `thetaSeries_realModel_leechLattice_eq_E_twelve_sub_mul_discriminant`; lattice = Construction B of the Golay code glued along `(-3/2, 1/2, …, 1/2)`, form = dot/2; `minimum_leechLattice`, `vectorsOfNorm_two_leechLattice = ∅`, `ncard_vectorsOfNorm_four_leechLattice = 196560` | `gh:TauCetiProject/TauCeti/blob/b1f62893dc0edf54f08fcd82ee0a71ad9ed3fd70/TauCeti/NumberTheory/ModularForms/ThetaSeries/Leech.lean` | Apache-2.0 | v4.37.0-rc2 / `a7bad5ae`. Scout: same file blob at tag `v4.36.0` (`d91980bd`, Lean v4.36.0, Mathlib `fc4f59e5`); absent at tags ≤ v4.35.0 | statement and `representationNumber` definition read by me; closure of 822 modules / 273,212 lines scanned clean by the lattice scout. Not built, `#print axioms` not run. README: AI-written, AI-reviewed | **M5 in full** (roadmap: ≥ 20 sessions) |
| I2 | TauCeti general rank 24: `representationNumber_two_mul_of_finrank_eq_twenty_four` (even, unimodular, rank 24) | same repo, `.../ThetaSeries/RankTwentyFour.lean` | Apache-2.0 | same | statement read by two scouts, inside the closure above | nothing extra for M5; gives every Niemeier theta series |
| I3 | TauCeti A₂: `representationNumber_typeARootLattice_two_mul : ((typeARootLattice 2).representationNumber (2 * m) : ℤ) = 6 * ∑ d ∈ m.divisors, kroneckerSym (-3) d` | same repo, `.../ThetaSeries/A2.lean` | Apache-2.0 | same | statement read; closure 1,944 modules / 594,160 lines scanned clean | **L1 = S1** (roadmap: 6–10 sessions), up to a normalisation bridge |
| I4 | TauCeti τ: `discriminant_qExpansion_coeff_mul`, `discriminant_qExpansion_coeff_prime_pow_add_two`, `discriminantEigenform : Eigenform 1 12`, `LSeries_eulerProduct_hasProd`, `LSeries_ne_zero_of_lt_re` | same repo, `.../ModularForms/LevelOne/DiscriminantEigenform.lean`, `.../LFunction/EulerProduct.lean` | Apache-2.0 | same; scout: present at tags v4.35.0 and v4.36.0 | 6 files read by the analysis scout, scan clean; their Hecke imports not read | M6: Mordell and the Euler product of L(Δ), Re s > 13/2 |
| I5 | TauCeti Rouché and Hurwitz: `rouche`, `rouche_symm`, `rouche_existsUnique_eq_zero_and_deriv_ne_zero_iff`, `hurwitz_eventually_exists_eq_zero` | same repo, `TauCeti/Analysis/Complex/Conformal/{Rouche,Hurwitz}.lean` | Apache-2.0 | same; `Rouche.lean` **and `Hurwitz.lean`** also at tag `v4.34.0-rc2` (`fbb1ce3c`, Lean `v4.34.0-rc2` read in its `lean-toolchain`, Mathlib `44ac711a`; *corrected by the independent check:* toolchain no longer inferred, Hurwitz added; the statements there take an extra `hR : 0 < R` / `[l.NeBot]`) | statements read by two scouts; scan clean; `Contour/Argument/*` dependencies not read | M3′ only if zeros must be counted in a square; M6 |
| I6 | TauCeti rectangle argument principle `argumentPrinciple_rectBoundary_zeroCount` | same repo, `TauCeti/Analysis/Contour/Argument/Rectangle/Divisor.lean` | Apache-2.0 | same; scout: from tag v4.36.0 | 65 lines read; dependencies seen by name only | M3′ in the Python formulation (one zero per square) |
| I7 | TauCeti Kronecker for linear flows `AddCircle.denseRange_coe_add_mul_iff`; Weyl `tendsto_inv_smul_intervalIntegral` | same repo, `TauCeti/Analysis/Fourier/Kronecker.lean` | Apache-2.0 | same; scout: from tag v4.36.0 | statement read by two scouts; scan clean | M6 (Bohr torus argument) |
| I8 | Deligne for τ(p): `theorem ramanujan_petersson : ∀ p : ℕ, Prime p → ‖τ p‖ ≤ 2 * (p : ℝ) ^ ((11 : ℝ) / 2)`, τ = coefficient of `qExpansion 1 discriminant`; also `tau_eq_coeff_prod` | `gh:AxiomMath/RamanujanPetersson/blob/370925d38490a88e5e8c302ea3a9086279eb8f2b/RamanujanPetersson/RamanujanTau.lean` | Apache-2.0 | v4.36.0 / `6c9a0a07`; needs AxiomMath/Stacks `73a233be` and a vendored TauCeti | files named in the scout reports were read; grep over 1,261 files finds `sorry` only in the two challenge statements (*independent check:* plus the word in comments of two vendored TauCeti files, no proof); Stacks (64,213 files) grepped only. Comparator not run | M6: `hDeligne` becomes a theorem. Primes only; \|τ(n)\| ≤ d(n) n^{11/2} not found |
| I9 | PrimeNumberTheoremAnd `rectangleIntegral_logDeriv_eq_sum_meromorphicOrderAt` | `gh:AlexKontorovich/PrimeNumberTheoremAnd/blob/471f10c8164d59ed782680c5cd5d884e632e43c9/PrimeNumberTheoremAnd/RectangleArgumentPrinciple.lean` | Apache-2.0 | v4.36.0 / `fc4f59e5` | 370 lines read; 0 `sorry` in the file | lighter alternative to I6 |
| I10 | Mathlib `dyadic_interval` tactic (`Mathlib/Tactic/Inclusion`, real-valued) | `gh:leanprover-community/mathlib4/tree/e802adfc3406c13b0c44850fe9a68fe081f381f5/Mathlib/Tactic/Inclusion` | Apache-2.0 | master (Lean v4.37.0); absent at our pin; *independent check:* the directory exists at `fc4f59e5`, but its `IntervalDyadicReal` extension has `Exp` only there (no `Log`, `Rpow`, `Cos`, `Pi`, which master has) | tests read by the analysis scout | real-axis enclosures for M2c/M2d; not needed if `LeechEncl` works |
| I11 | deepmind PaperLib discrete Kronecker `exists_nat_abs_mul_sub_sub_lt_of_isNonResonantModZ` (also a `q ≥ N` version) | `gh:google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Dynamics/Torus/KroneckerApprox.lean` (hash added by the independent check: `main` on 16 Dec 2026) | Apache-2.0 | v4.36.0; depends on TauCeti v4.36.0 | 370 lines read; scan clean in the two files read | alternative to P5/I7 |

### 1c. Looked at and set aside

| Item | Pin | Why not |
|---|---|---|
| math-inc/Sphere-Packing-Lean @ `1e98fb49` (dimension 24 with uniqueness, Apache-2.0) | Lean v4.28.0 | public statements: modularity of θ, the coefficient 196560, and θ_L = θ_Leech for even unimodular rootless L; **no** public θ = E₁₂ − (65520/691)Δ, no a(n) formula. *Nuance added by the independent check:* the extremal form `E₄^3 - 720 • Δ` and the lemma "weight 12, a₀ = a₁ = 0 ⇒ 0" are in `.../Niemeier/RootlessCase/{ThetaExtremal,ThetaEquality}.lean`, so the identity is used inside proofs but not exported for all coefficients. This answers the roadmap's "to check" item |
| thefundamentaltheor3m/Sphere-Packing-Lean @ `9cc76ab7` | v4.37.0-rc1 | dimension 8 only, 20 files with `sorry` |
| thefundamentaltheor3m/SphereCeti @ `58768c45` | v4.36.0-rc2 | useful only as an example of a small project that pins TauCeti |
| LeanCert @ `fe6aa490` (Apache-2.0) | v4.36.0 | default path is `native_decide`; real-valued; no complex head sums |
| FloatLib @ `802f9bb9` (MIT) | v4.37.0 | design ideas only (outward rounding to fixed width, exp(i t) table) |
| girving/interval tactics, lean-krawcheck | v4.35.0 / v4.27 | `native_decide` |
| lean-interval-bounds @ `0c05fb2c` | v4.33.0-rc1 | 6-digit `norm_num` bounds, small arguments only |
| PseudoPrimeLean @ `13bf9357` | v4.37.0-rc2 | ideas: n^(−s) at primes only, composites by one rounded product (`LeechEncl` already has `Mem.cpow_mul`); one global fixed-point scale |
| Qiuzhen-CFSG Leech file | v4.33.0 | file header carries an "ATLAS Research and Attribution License 1.0": **do not copy** |
| anthropics/formal-math `lattices/` @ `6bb031d7`, KitaKen1 @ `265017ef`, AxiomMath/CFSG | v4.34.1 / v4.33.1 / v4.36.0 | Leech definitions without theta series |
| openai/math `rectangle_rouche` (already in the roadmap) | v4.34.1 | superseded: R3 gives "exactly one zero" by Newton, and TauCeti has a general Rouché |
| Nakamura–Pańkowski 2016 (arXiv:1501.02045), Pańkowski–Righetti (arXiv:1909.08301) | — | read in full by the literature scout: existence proofs are non-constructive and need Euler product, Deligne-type density, Kronecker, Landau, Rouché. **No shortcut for F1.1** |

## 2. Cheapest route per open milestone

"Old" is the estimate in `ROADMAP_LEECH.md` section 3. Sessions as defined there.

| id | Old | New (my estimate) | Cheapest route now | Why |
|---|---|---|---|---|
| **R2** | 3–5, "absent" | 0 producer sessions; 1 verifier session | Local `LeechEM.lean` (committed `ae29c85`, proposed tier A). Reviewer compares the remainder with P2 (smmercuri form) and with IEANTN order 4 (‖P4(s)‖N^{−σ−3}/(720(σ+3))) | already written; roadmap row is out of date |
| **R3** | 2–3 | 0 producer; 1 verifier | Local `LeechZeroExist.lean` (committed `2e4574d`, proposed tier A): `exists_unique_zero_of_deriv_approx` gives exactly one zero in a closed disk | Rouché not needed for one zero; openai/math and the qfenv pin drop out of the M3 path |
| **R1** | 3–5 | 0–1 producer (finish and time `LeechEncl.lean`); 1 verifier | Local `LeechEncl.lean`, closed by `decide +kernel`. Fallback: port P1 (same Lean toolchain, 1,089 lines); second fallback: port P3 | a zero-dependency checker already exists as a file; whether it builds and how fast the kernel runs it is **unknown** (step 1 below) |
| **M2c / M2d** | 2–4 after R1 | 1–2 after R1 | One real point σ₀ = 13.412 = 3353/250: prove Z(σ₀) < 2·196560·2^{−σ₀} with Z(σ₀) = (65520/691)(ζ(σ₀)ζ(σ₀−11) − L(Δ,σ₀)); ζ at 13.412 and 2.412 by `LeechEM`, L(Δ,σ₀) by a partial sum of about 30–60 terms with the tail from `norm_tau_le`; terms by `LeechEncl`. For Re s ≥ σ₀ the terms (2/n)^σ decrease, as in M2a/M2b | replaces 600 `rpow` enclosures at relative 10⁻⁵ by a few dozen; this is the roadmap's own "alternative route" and the method of `certify_dominance.py`. The margin is 0.016 out of 18.03, so the error budget must be fixed by a dry run before any Lean work |
| **M3** | 3 after R1–R3 | 2–3 after R1 | Certificate at c ≈ 12.38401494645 + 23.32995957480 i: enclose Z(c) by `leech_LSeries_eq_zeta_sub_tau` + `LeechEM` + `LeechEncl` + `norm_tau_le`, then apply `leech_exists_unique_zero_of_deriv_approx` or `exists_zero_of_second_deriv_bound`. The derivative data can come from a Cauchy estimate with sup‖Z‖ ≤ Z(Re s) on a larger disk (real-axis evaluation, same tools as M2d) | no external item needed; the open choice is which R3 criterion fits the numbers (step 2) |
| **M3′** | "with automation" | not estimated | One certificate per zero with the M3 template; "exactly one zero in a closed disk" from R3. A statement "one zero in each **square**" would need I5/I6 (pin move) or a covering argument | the Python claim is about squares, the cheap Lean claim is about disks: this is a statement choice for Xav. Heights up to 1000 need larger N and precision; kernel cost unknown |
| **M4** | 8–15 | 3–5, **route not yet checked by anyone** | Proposal (mine, unverified): for an absolutely convergent Dirichlet series, if τ·log p/(2π) is within η of an integer for all primes p ≤ N, then ‖Z(s+iτ) − Z(s)‖ is small uniformly on the M3 disk. Then `exists_zero_of_approx_on_sphere` (already in `LeechZeroExist.lean`) gives a zero of Z near c + iτ, with the lower bound of ‖Z‖ on the circle from `norm_sub_sub_mul_le`. The τ come from **homogeneous** simultaneous Dirichlet approximation (pigeonhole), taken as multiples q·T so that τ ≥ T | needs no Kronecker, no Hurwitz, no Euler product, no pin move. Missing at our pin: simultaneous Dirichlet approximation (only the one-dimensional `Real.exists_int_int_abs_mul_sub_le` was found; *independent check:* TauCeti has `TauCeti.simultaneous_dirichlet` in `NumberTheory/DiophantineApproximation/Dirichlet.lean`, from tag `v4.35.0`, see section 6). The frozen statement F1.2 (`leech_zeta_infinitely_many_zeros_beyond_abscissa`; *corrected by the independent check:* the Lean statement says `12.36 < s.re`, only its docstring says 12.37) must be read against what this argument delivers before starting |
| **M5** | ≥ 20 | 1–2 for the bridge + one long build + 1 verifier, **only after a pin decision** | Bridge to I1 in a second Lake package (section 4, option B): `leechCoeff m = leechLattice.representationNumber (2 * m)` from M1b (`691 * leechCoeff n = 65520 * (σ 11 n - tau n)`) and `CuspForm.coe_discriminant` | the right-hand side of I1 is literally our M1b form; porting 822 modules back is not realistic. Until built and audited, M5 stays [L] |
| **M6** | ≥ 25 | 10–15 with imports, rough; unchanged without | Imports I4 (Euler product, Mordell), I7 (Kronecker flow), I5 (Hurwitz); Deligne stays a hypothesis written exactly as I8's statement, to be discharged later; Krawczyk and the N = 300000 computation remain ours. At our pin: P4 + P5 ports | the items the roadmap lists as absent exist in TauCeti; the numerical part is untouched by any library found |
| **L1 = S1** | 6–10 | 1–2 for the bridge + a heavier build (1,944 modules), only after a pin decision; else unchanged | Bridge to I3 from `typeARootLattice 2` at norm 2m to the roadmap's A₂ normalisation | statement is exactly r_{A2}; outside the Leech milestone |
| L2, U1 | 2–3, ≥ 10 | unchanged | — | no new item found (TauCeti has a general `epsteinZeta`, reported by the literature scout, not examined for L2) |

Roadmap rows now out of date (proposed corrections, **not applied**): section 2 "Euler–Maclaurin absent" (done
locally), "Argument principle, Rouché: only openai/math", "Kronecker, Hurwitz absent", "Hecke operators / Euler
product absent", "Deligne out of reach", "Theta series of a lattice, Leech lattice, Golay code absent" — all still
true **for Mathlib**, no longer true for third-party libraries; the "To check" note on Sphere-Packing-Lean is
answered (section 1c); the LeanCert note is answered (Lean v4.36.0, `native_decide` by default).

### 2a. Status of the rows above (updated 16 Dec 2026, night; routes and estimates above left as written)

All "done" items are **proposed tier A (awaiting review)**; no tier is promoted here. Details and commits in
`ROADMAP_LEECH.md` §3a; external `leanchecker` replay of the built oleans in `LEECH_KERNEL_REPLAY.md` (`7d0faf8`: 12/12 rc=0).

| id | Status |
|---|---|
| R1 | done (`91d8550`, `LeechEncl.lean`), verified accept_with_notes (`ec32367`) |
| R2 | done (`ae29c85`, `LeechEM.lean`), verified accept_with_notes (`ec32367`) |
| R3 | done (`2e4574d`, `LeechZeroExist.lean`), verified accept_with_notes (`ec32367`) |
| M2c / M2d | M2d done at **13.412** by the one-point route of this table (`77fb60a`, `LeechM2d.lean`, 30 terms), verified accept (`8c703fa`); M2c not needed |
| M3 | done (`0da5c8b`, `LeechZero1.lean`), verified accept_with_notes (`cd9dfb2`) |
| M5 | done by option B of section 4 (`60fcc94`, package `lean-m5/`, Lean 4.36.0, TauCeti `d91980bd`), verified accept_with_notes (`905ba34`, `lean-m5/BRIDGE_VERIFY.md`) |
| M3′ | done in disk form (51/51, plus F6), verified (`3f73b0e`, `e3b1bd1`); squares form not claimed (Xav's choice) |
| M4 | **open**; the Dirichlet-approximation route above is still unchecked; scout candidate in `LEECH_M4_SCOUT.md` (`d4341e5`, not in the library, no tier) |
| M6, L1, L2, U1 | **open** |
| Gates | **open**: `LeechZeros.a` replacement, pin policy, human reading of `lean-m5/verify/Ground.lean` definitions, tier promotions |

## 3. Next five steps

One Lean build at a time (another workflow is compiling now). Each step ends with a request for independent
verification; no step promotes a tier.

1. **Close R1 on the local file and measure it.** Let the current workflow finish `LeechEncl.lean`; then build it,
   run `#print axioms` on `norm_cpow_sub_le_of_checkAuto`, and time one `decide +kernel` check of
   n^(−s) for n = 2 and n = 599 at s = 12.384 + 23.33i with error 10⁻¹².
   *Kill:* if the file does not close in one more session, or one check takes more than 60 s or hits the kernel's
   numeral limit, stop and port P1 (IEANTN, same toolchain). If P1 does not compile on `85e3a25e` within one
   session, report to Xav; do not start P3.
2. **Dry run of the M3 and M2d certificates in Python (no Lean).** With python-flint, fix N, the Euler–Maclaurin
   order m, the precision p, the radius r, and the R3 criterion; write the error budget (ζ remainder, τ tail,
   enclosure radii) next to the margins. Use `verify.py`-style runs, not `scan.py`.
   *Kill:* if no parameter set leaves a factor 10 between the margin and the summed error bounds for M3, change the
   criterion (circle criterion `leech_exists_zero_of_norm_lt_on_sphere`) once; if that also fails, stop. For M2d,
   if the budget does not fit at 13.412 with ≤ 100 terms, target 13.42 (M2c) and say so.
3. **M3: the certificate file** (new file; `LeechZeros.lean` untouched until Xav rules on the gate for
   `LeechZeros.a`). State the zero together with `LSeriesSummable`.
   *Kill:* 3 sessions without a closed theorem, or a total kernel time above 30 min for the file: stop, commit the
   closed lemmas, and report which bound is missing.
4. **M2d by the one-point route**, reusing the step 3 machinery on the real axis.
   *Kill:* 2 sessions; or, if the Lean-side enclosure error exceeds the dry-run budget, fall back to M2c.
5. **Put the pin gate to Xav (section 4), then act on the answer.**
   If option B is chosen: create the bridge package under `/mnt/data`, try the prebuilt cache the TauCeti lakefile
   advertises (`lake cache get --package=TauCeti`, never tested), build as one detached sequential night job, run
   `#print axioms` on the bridge.
   *Kill:* no cache **and** the 822-module build not finished in one night, or axioms beyond
   `[propext, Classical.choice, Quot.sound]`, or `LeechCoeff.lean`/`LeechTau.lean` not compiling on the newer
   Mathlib within one session: stop, M5 stays [L] with TauCeti cited as an unverified external formalisation.
   If option A is chosen: do the M4 route of section 2 instead, starting with a one-page written proof checked
   against the frozen F1.2 statement.
   *Kill:* if that proof needs more than homogeneous Dirichlet approximation and the R3 lemmas, stop and return
   M4 to "8–15 sessions or pin move".

## 4. Pin and licence strategy (the choice is Xav's)

| Option | What it means | Gains | Costs and risks |
|---|---|---|---|
| **A. Stay on the pin** (v4.34.0-rc2 / `85e3a25e`) | local files for R1–R3, M2d, M3, M3′ (disk form), M4 by the Dirichlet route; ports P1/P4/P5 only if needed | no rebuild of the nine Leech files; nothing external in the trust base | M5 and L1 stay [L]; M6 stays at ≥ 25 sessions minus what P4/P5 give |
| **B. Second small package** (for example `lean-m5/`, sources and build under `/mnt/data`), pinned to TauCeti tag `v4.36.0` (`d91980bd`, stable Lean) or `b1f62893` | contains copies of `LeechCoeff.lean`, `LeechTau.lean` and the bridge theorems only; the main pin does not move | M5 (I1), then optionally L1 (I3), M6 inputs (I4, I5, I7) | two pins to maintain; TauCeti sparse checkout is 1.4 GB of source, build size and time unknown; AI-written dependency of 273k lines in the trust chain of M5 (kernel-checked once built, but the **definitions** `leechLattice` → Construction B → Golay code must be read by a human once); copied files can drift from the originals |
| **C. Move the whole repo** to Lean 4.36/4.37 | everything in section 1b becomes an import | one pin | all nine Leech files and D5/D6 rebuilt and re-verified; reviews in progress (M2e, R2, R3) restart; Mathlib oleans rebuilt (6 GB today) |

My recommendation, for Xav to accept or reject: **A now** (steps 1–4 need nothing external), **B for M5** once M3 is
closed and verified. I see no case for C at present. Deligne (I8) should not be imported in either case for now:
it pulls AxiomMath/Stacks (64,213 files) for one hypothesis that can stay explicit.

Licence. This repository is MIT. Everything in sections 1a and 1b is Apache-2.0, except the three IEANTN files
(MIT headers inside an Apache-2.0 repository) and FloatLib (MIT).
- Importing a dependency through Lake copies nothing into the repo: cite the pinned commit in the paper and README.
- A ported file keeps its original copyright header and licence notice, states that it was modified, and the repo
  needs a copy of the Apache-2.0 text (for example `lean/third_party/LICENSE-APACHE` and a `NOTICE` line). Mixing
  Apache-2.0 files into an MIT repository is common practice, but how to label it is Xav's decision, and I am not a
  lawyer.
- Do not copy from the Qiuzhen-CFSG `AtlasPort` file (non-standard ATLAS licence).
- OEIS data is CC BY-NC: use it for cross-checks, do not redistribute tables from it in the repo.

Trust base to state in logs and in the paper: `decide +kernel` relies on the Lean kernel's GMP arithmetic on
literals, the same as the existing Bernoulli steps, and adds no axiom; `native_decide` remains forbidden.

## 5. What stays uncertain, and what was not covered

Uncertain:
- **Nothing external was compiled.** Every import or port can fail on names, on the `module` system, or on
  Mathlib drift. Scout scans are text searches; TauCeti's CI axiom audit was not confirmed as passing.
- `LeechEncl.lean`: build status, kernel time and reachable precision are unknown. The timings quoted for other
  libraries (46 CPU-ms per zero, about 0.1 ms per rounded operation) are their authors' figures on other code.
- R2, R3, M2e and the normalisation are "proposed tier A (awaiting review)", not accepted.
- The M4 route in section 2 is my proposal; nobody has written it out or compared it with the frozen F1.2 statement.
- The M3 criterion and all numeric budgets (N, m, p, r, number of L(Δ) terms) are undecided until step 2.
- TauCeti: build time, disk use, and whether the prebuilt cache exists. The tag `v4.34.0-rc2` toolchain is inferred
  from its name. Whether `Mathlib/Tactic/Inclusion` exists at `fc4f59e5` was not checked.
- Three items had no recorded commit hash (IEANTN, azurite, deepmind/formal-papers were read at `main` on
  16 Dec 2026). *Independent check:* the `main` hashes of 16 Dec 2026 are now in section 1.
- Deligne in Lean (I8): 105k lines plus Stacks, grepped only; comparator not run.

Not covered:
- Bohr almost periodicity and Landau's theorem in Lean: not found, but the TauCeti tree listing was truncated
  (`NumberTheory` M–Z, `Topology` not searched) and several GitHub code searches stopped on the rate limit, so
  small independent repositories are under-covered.
- Krawczyk / interval Newton for complex functions in Lean: not searched (one repository seen, `native_decide`).
- Isabelle, Rocq, HOL Light: one web search only; no Leech lattice, Golay code or lattice theta series found.
- A Lean checker that consumes Arb balls: not found; every project recomputes inside Lean.
- Repositories seen in listings but not opened: bjbraams/lean-CA, kim-em/hex-dev, leanprover/hex-roots-theory,
  teal-sea/zeta-lab, alerad/leancert-bridge, anthropics/formal-math `zeta23`, AxiomMath/CFSG beyond one header.
- No scout report on the owner's own repositories, the GCP disks or the GCP endpoints reached me. A directory
  `/mnt/data/xdev-cache/leech-scout/own/` exists (ten clones); I did not read it. If a report on it exists, it
  should be merged into section 1.
- U1 (Montgomery), L2 and the F6 lower bound were not looked at by any scout.

Local read-only copies: `/mnt/data/xdev-cache/leech-scout/` (`TauCetiProject_TauCeti`, `numerics/`, `raw/`,
`analysis-1797428474/`, `math-inc_Sphere-Packing-Lean`, …). `analysis-1797428474/stacks-clone` is 1.4 GB.

Verification requested: a second agent or Xav should recheck the table of section 0 and the estimates of
section 2 before this plan is used to change `ROADMAP_LEECH.md`.

## 6. Independent check

Written 16 Dec 2026 (about 15:30 CET) by a second agent (Claude Code) that wrote none of sections 0–5. Goal: refute
the facts the plan depends on. **Nothing was built or run**: no `lake`, no `lean`, no third-party script. "Scan"
means my own text search for `sorry`, `native_decide`, `axiom`, `ofReduceBool`, `implemented_by`, `unsafe`,
`extern`, `opaque`. A clean scan is not a kernel check and not `#print axioms`. No tier is promoted.

How I checked. GitHub REST API without token (repository metadata, commits, tags, file contents at a fixed ref,
4 code searches); the local clones under `/mnt/data/xdev-cache/leech-scout/` (their `HEAD` compared with the API);
my own import-closure script (follows `import` lines inside one package, then scans every module reached); files
fetched by me into the new directories `check-ieantn/`, `check-zetalab/`, `check-azurite/`, `check-misc/` there.

### 6a. What I changed in place (sections 1, 2, 5)

1. P1: commit hash added; "these files have MIT headers" was **false for two of three files** (only
   `IntervalCExp.lean` has one); provenance `teal-sea/zeta-lab` and the licence file added.
2. P4, I11: commit hashes added.
3. I5: the toolchain of tag `v4.34.0-rc2` is read, not inferred; `Hurwitz.lean` is at that tag too.
4. I10: `Mathlib/Tactic/Inclusion` exists at `fc4f59e5`, with `Exp` only.
5. I8: wording on where the word `sorry` occurs.
6. 1c, math-inc: the plan understated what the project contains (nuance added, conclusion unchanged).
7. M4 row: the frozen F1.2 statement says `12.36 < s.re` (the plan said 12.37); pointer to
   `TauCeti.simultaneous_dirichlet`.
8. Section 5: the "no recorded hash" bullet.

Nothing else was edited. Session estimates were not touched.

### 6b. Verdict per item

"Read" = I read the statement in the source at the commit given. "Closure scan" = my script, whole import closure
inside the package (Mathlib itself is not scanned).

| # | Verdict | What I read, and at which ref |
|---|---|---|
| I1 | **Confirmed** (text level) | `TauCetiProject/TauCeti` exists, Apache-2.0 (API and `LICENSE`), commit `b1f62893…` exists (16 Dec 2026 08:48 UTC), Lean `v4.37.0-rc2`, Mathlib `a7bad5ae…`. Read: `representationNumber_leechLattice_two_mul {m : ℕ} (hm : m ≠ 0) : (leechLattice.representationNumber (2 * m) : ℂ) = 65520 / 691 * (σ 11 m - (qExpansion 1 ModularForm.discriminant).coeff m)`; both theta theorems; `representationNumber L n = (L.vectorsOfNorm n).ncard`; `leechLattice` = `constructionBLattice.ofIsotropicSubgroup …` with shift `(-3/2, 1/2, …)` and form dot/2; `minimum_leechLattice`, `vectorsOfNorm_two_leechLattice = ∅`, `ncard_vectorsOfNorm_four_leechLattice = 196560`; `representationNumber_two_mul_of_finrank_eq_twenty_four`. Closure scan: **822 modules, 273,212 lines, 0 hits** (the scout's figures reproduce exactly). Same file blob (`3575fece`) at tag `v4.36.0` (`d91980bd`, Lean `v4.36.0`, Mathlib `fc4f59e5`); absent at `v4.35.0` and below. Not read: the 800+ dependency proofs. Not checked: build, `#print axioms`, CI status |
| I2 | Confirmed | statement read (hypotheses `IsEven`, `IsUnimodular`, `finrank ℝ E = 24`, `m ≠ 0`); inside the I1 closure |
| I3 | Confirmed | statement read; it has the hypothesis `(hm : m ≠ 0)`, which the plan's quote omits. Closure scan: 1,944 modules, 594,160 lines, 0 hits. File differs between `v4.36.0` and `b1f62893`; absent at `v4.35.0` |
| I4 | Confirmed | read `discriminant_qExpansion_coeff_mul` (coprime `m n`), `…_prime_pow_add_two`, `discriminantEigenform : Eigenform 1 12`, `LSeries_eulerProduct_hasProd` and `LSeries_ne_zero_of_lt_re` (two versions each, `Eigenform` and `Newform`; hypothesis `((k : ℝ) + 1) / 2 < s.re`, so Re s > 13/2 for Δ; the `Eigenform` version needs `coeff 1 = 1`). Closure scans: 835 and 898 modules, 0 hits. Present at tags `v4.35.0` and `v4.36.0`, absent at `v4.34.0` |
| I5 | Confirmed, plan corrected | read `rouche`, `rouche_symm`, `rouche_existsUnique_eq_zero_and_deriv_ne_zero_iff`, `hurwitz_eventually_exists_eq_zero` at `b1f62893`. Closure scans: 442 and 484 modules, 0 hits. At tag `v4.34.0-rc2` I read the theorem names only (`rouche`, `rouche_symm`, `hurwitz_eventually_exists_eq_zero` are there); that tag's Mathlib (`44ac711a`) is not ours (`85e3a25e`), so it is not a drop-in |
| I6 | Confirmed | statement read (65-line file; needs `hnonneg`, i.e. no poles in the rectangle). Closure scan: 606 modules, 0 hits. From tag `v4.36.0` |
| I7 | Confirmed | read `TauCeti.AddCircle.denseRange_coe_add_mul_iff` and `TauCeti.UnitAddTorus.tendsto_inv_smul_intervalIntegral`. Closure scan: 335 modules, 0 hits. From tag `v4.36.0` |
| I8 | Confirmed as quoted; **not verifiable by me beyond text** | `AxiomMath/RamanujanPetersson` `370925d3…` is `main`, Apache-2.0, Lean `v4.36.0`, Mathlib `6c9a0a07…`, Stacks `73a233be…` (exists; Lean `v4.36.0`). Statement read in the scout's saved copy of `RamanujanTau.lean` (not re-fetched): as quoted; `τ n := (qExpansion 1 discriminant).coeff n`; the proof is one line calling `RamanujanPetersson.norm_tau_le`. 1,261 `.lean` files (tree API). GitHub code search: `native_decide` 0 hits; `sorry` in `Challenge/Basic.lean` and in comments of two vendored TauCeti files. In Stacks, code search at `main` finds the word `sorry` in 18 files; the 4 I opened at the pinned commit have it in comments only, one of which speaks of "a `sorry` definition" for Tag 01NR twists. **I did not establish that the dependency chain of `ramanujan_petersson` is sorry-free.** `comparator.json` permits only the three standard axioms, but it names the general theorems, not `ramanujan_petersson`; comparator not run. The plan's advice (keep Deligne as an explicit hypothesis) stands |
| I9 | Confirmed | `AlexKontorovich/PrimeNumberTheoremAnd` `471f10c8…` is `main`, Apache-2.0, Lean `v4.36.0`, Mathlib `fc4f59e5`. Statement read (370-line file, 0 hits). It needs `MeromorphicOn (logDeriv f)`, finite orders and no divisor point on the border. Its two project-internal imports not read |
| I10 | Confirmed, plan corrected | directory listing only (tree API) at `e802adfc` (Lean `v4.37.0`), `fc4f59e5`, `a7bad5ae`, and absent at `85e3a25e`. No file content read |
| I11 | Confirmed | file fetched at `6fbdced1…` (identical to the scout's copy); statement read; Lean `v4.36.0`, depends on TauCeti `d91980bd` and Mathlib `fc4f59e5`. Its import `KroneckerClosure` not read |
| P1 | Confirmed, licence statement corrected | `teorth/IEANTN` `4563935d…`, Apache-2.0; subproject Lean `v4.34.0-rc2`, Mathlib `71a80585…` (manifest read). Three files fetched (202 + 322 + 565 = 1,089 lines), byte-identical to the scout's copies and to `teal-sea/zeta-lab` `31fad937…` `lean/ZetaLean/`. Read: `exp_lower`, `logQ`, `contains_logQ`, `contains_expC`, `dirichletTerm`, `contains_dirichletTerm`, `contains_dirichletTermBox` (complex `s` in a box). 0 hits. They use `public import Mathlib` and `module`. The **upstream** pin is Lean `v4.35.0-rc2` / Mathlib `06535612…`; IEANTN is the copy that sits on our Lean version |
| P2 | Confirmed | `smmercuri/zeta` `4704234d…` is `main`, Apache-2.0, Lean `v4.35.0`, Mathlib `56a00585…`. Read both statements and `zetaRemainderBound` = `‖s + (2M+1)‖ / (s.re + (2M+1)) * ‖B_{2M+2}/(2M+2)! * (s)_{2M+1} * N^(-s-(2M+1))‖`, hypothesis `-(2M+1) < s.re`. No hit in `Zeta/EulerMaclaurin` |
| P3 | Confirmed, one caveat | `Enclosure` + `Fast`: 7,705 lines by my count (plan: 7,665). No `sorry`/`native_decide`. `Fast/Lit.lean:57` has `@[implemented_by natLitSharedImpl]` on a `meta def` that builds `Expr` literals: this is elaboration-time code, the kernel still checks the terms, but the plan's "scan clean" did not search for `implemented_by`. `Fast` is compiled natively and loaded as a plugin (`precompileModules = true`), which matters for a port. The 46 CPU-ms figure is in the README table (kernel layer, height 10,011); it is for zeros on the critical line by Riemann–Siegel, not for complex head sums |
| P4 | Confirmed | `mhogrefe/azurite` `1e8db4e5…`, Apache-2.0 (API; file header says Apache 2.0, Copyright Mikhail Hogrefe), Lean `v4.36.0`, Mathlib `fc4f59e5`. 189 + 494 = 683 lines, 0 hits, Mathlib-only imports. Read `ramanujanTau (n : ℕ) : ℤ`, `ramanujanTau_hecke` (l. 390), `ramanujanTau_mul` (l. 463). `ramanujanTau_eq_coeff` seen in the docstring only |
| P5 | Confirmed | statement read; closure of 3 TauCeti modules, 445 lines, 0 hits. Present at tag `v4.36.0` (other blob), absent at `v4.35.0` |
| P6 | Confirmed | `girving/interval` `2562d37b…` is `main`, Apache-2.0, Lean `v4.35.0`, Mathlib `56a00585…`. Statement read. Closure scan from `Interval.EulerMaclaurin.RemainderBound`: 8 modules, 1,566 lines, 0 hits (so this lemma does not depend on the `native_decide` tactics) |
| P7 | Not rechecked | except: Mathlib at our pin has only the one-dimensional Dirichlet lemma (grep of `NumberTheory/`, confirmed) |
| P8 | Partly | LMFDB page read: label `1.12.a.a`, τ(2..10) = −24, 252, −1472, 4830, −6048, −16744, 84480, −113643, −115920. L-function label, OEIS and the Nebe–Sloane page not rechecked; licences not rechecked |
| 1c | Confirmed for what I looked at | `math-inc/Sphere-Packing-Lean` `1e98fb49…` is a fork of `thefundamentaltheor3m/Sphere-Packing-Lean`, Lean `v4.28.0`, 830 `.lean` files, 0 files with `sorry` (see the nuance in 1c). `thefundamentaltheor3m` `9cc76ab7…` Lean `v4.37.0-rc1`, 20 files with the word `sorry`. SphereCeti `58768c45…` `v4.36.0-rc2`. LeanCert `fe6aa490…` `v4.36.0`, README l. 145: `native` (default) = `native_decide`. FloatLib `802f9bb9…` MIT, `v4.37.0`. Qiuzhen-CFSG: header "ATLAS Research and Attribution License 1.0" read; repo Lean `v4.33.0`. Toolchains of anthropics/formal-math `lattices` (`v4.34.1`), KitaKen1 (`v4.33.1`), AxiomMath/CFSG (`v4.36.0`), PseudoPrimeLean, lean-interval-bounds, lean-krawcheck: as stated. arXiv:1501.02045 (Nakamura–Pańkowski) and arXiv:1909.08301 (Pańkowski–Righetti) exist with those authors; abstracts read, papers not read, so "no shortcut for F1.1" is not rechecked |
| §0 | Confirmed | R2 `ae29c85` and R3 `2e4574d` are in `git log`; `LeechEncl.lean` is untracked; our pin is Lean `v4.34.0-rc2` / Mathlib `85e3a25e…` (`lean-toolchain`, `lakefile.lean`). The TauCeti working tree is 1.1 GB, 71,790 `.lean` files (section 4 says 1.4 GB) |

### 6c. The mathematical shortcuts

**M2c/M2d by one real point — sound.** With a(n) ≥ 0 (M1) and Re s = σ > 12:
‖Z(s)‖ ≥ a(2) 2^{−σ} − Σ_{n≥3} a(n) n^{−σ} = 2 a(2) 2^{−σ} − Z(σ), so Z(s) ≠ 0 as soon as
Σ_{n≥3} a(n) (2/n)^σ < a(2). The left side decreases in σ, so the single inequality at σ₀ = 3353/250 covers
Re s ≥ σ₀. Z(σ₀) is given by `leech_LSeries_eq_zeta_sub_tau`, which holds for 12 < Re s, and that is the right
series (`LSeries leechCoeff`, summable for Re s > 12, so no junk value). Orders of magnitude, by hand, not
computed: 2 a(2) 2^{−σ₀} ≈ 36.07 and Z(σ₀) ≈ 36.05, so ζ(σ₀) ζ(σ₀ − 11) − L(Δ, σ₀) ≈ 0.38 must be enclosed to about
1.7·10⁻⁴ (0.016 × 691/65520). With `norm_tau_le`, the tail of L(Δ, σ₀) after N terms is at most
1.2 N^{−6.412}/6.412, about 7·10⁻⁸ at N = 10: fewer terms than the plan's 30–60 are enough. The tight part is
ζ(2.412) and the enclosure radii, as the plan says. The result is about the σ-formula series; "Leech" still
needs M5.

**M3 — nothing external needed; one remark.** The sup bound ‖Z(s)‖ ≤ Z(Re s) for the Cauchy estimate only works
on a disk inside Re s > 12, so its radius is below 0.384, and Z(σ) grows like 94.8 ζ(12)/(σ − 12) near 12. The
dry run of step 2 must show that this bound still leaves K < ‖a‖. Not computed here.

**M4 by Dirichlet approximation — I find the argument correct, with two simplifications.**
(a) For s in the closed disk, σ_min = Re c − r > 12:
‖Z(s + iτ) − Z(s)‖ ≤ Σ_{n ≤ N} a(n) n^{−σ_min} |n^{−iτ} − 1| + 2 Σ_{n > N} a(n) n^{−σ_min}. The tail tends to 0
because the series is summable, so N exists without any computation (it would be astronomically large at
σ_min ≈ 12.37, but it is never evaluated).
(b) The primes are not needed: apply homogeneous simultaneous approximation directly to the N numbers
T log n / (2π), n ≤ N. This gives an integer q ≥ 1 with every q T log n / (2π) within 1/Q of an integer, hence
|n^{−i q T} − 1| ≤ 2π/Q, and τ = qT ≥ T for T > 0. No factorisation, no linear independence of logarithms.
(c) `exists_zero_of_approx_on_sphere` then needs a positive lower bound of ‖Z‖ on a circle around the M3 zero
and ‖Z(c)‖ small, which is what M3 certifies. The zero found has Re > Re c − r and Im > T + Im c − r, which is
the frozen F1.2 (`12.36 < s.re ∧ T < s.im`) if r ≤ 0.02; for T ≤ 0 the M3 zero itself is a witness.
(d) So M4 depends on **M3 with a circle lower bound** (the Newton criterion alone does not give one directly;
`norm_sub_sub_mul_le` is the bridge the plan names) and on one pigeonhole lemma. That lemma exists:
`TauCeti.simultaneous_dirichlet (α : ι → ℝ) {Q : ℝ} (hQ : 1 < Q) : ∃ (x : ι → ℤ) (y : ℤ), 0 < y ∧ (y : ℝ) ≤ Q ^ Fintype.card ι ∧ ∀ i, |x i - α i * y| ≤ Q⁻¹`
(`gh:TauCetiProject/TauCeti/blob/b1f62893dc0edf54f08fcd82ee0a71ad9ed3fd70/TauCeti/NumberTheory/DiophantineApproximation/Dirichlet.lean`,
l. 223, Apache-2.0, statement read; closure 23 modules, 11,701 lines, 0 hits; present from tag `v4.35.0`, absent
at `v4.34.0`). It is proved there through geometry of numbers, so a port drags 23 modules; a direct pigeonhole
proof at our pin is probably shorter. It is a reference statement, not a dependency I recommend.
(e) F1.2 is stated for `LeechZeros.a`, which is still `sorry`: the gate on that definition applies here too.

**M5 bridge — statement shape.** I1 holds for m ≠ 0 only, and `representationNumber 0 = 1` (the zero vector)
while the Dirichlet coefficient at 0 is irrelevant. The bridge must be stated for m ≥ 1. I1 uses
`ModularForm.discriminant`, ours uses `CuspForm.discriminant`; `CuspForm.coe_discriminant` is used in TauCeti's
own `RankTwentyFour.lean`, so the name exists at their pin. Whether `LeechCoeff.lean`/`LeechTau.lean` compile on
Mathlib `fc4f59e5` or `a7bad5ae` is unknown.

**Attribution.** `LeechZeroExist.lean` and zeta-lab's `DHZeroCriterion.lean` both have a theorem named
`exists_zero_of_norm_lt_on_sphere`. I compared them: different hypotheses (`DiffContOnCl` on the ball and a strict
inequality against the centre, versus entire `f` and a threshold ε), different conclusions (open ball versus
closed ball), different proofs. I see no sign of copying; the minimum-modulus criterion is classical. If the
paper describes the method, zeta-lab should be cited as prior Lean work using it.

### 6d. One project the plan did not open, and it matters for M3

`gh:teal-sea/zeta-lab` @ `31fad9371565f5e0a8117d620355da64e7b653c4` (MIT, `lean/` on Lean `v4.35.0-rc2`, Mathlib
`065356127b1dc0016f66b7283ce0ce2c4055aa55`). The plan lists it under "seen in listings but not opened". It is
the upstream of P1 and contains the closest existing analogue of M3: an off-line zero of a Dirichlet series
(Davenport–Heilbronn) certified in Lean.

- Read by me: `lean/ZetaLean/DHZeroCriterion.lean` (0 hits) — `exists_zero_of_norm_lt_on_sphere`,
  `exists_zero_of_norm_lt_on_frontier` (same criterion on a square), `davenport_heilbronn_of_certified_square`;
  theorem names of `DHCertSupport.lean` (`norm_deriv_DH_le`, `DH_lower_on_hcell`, `DH_lower_on_vcell`: lower bounds
  on boundary cells from a derivative bound) and of `BallTerm.lean`; `lean/DHChallenge.lean`, whose own text says
  it asserts the analytic half only and no zero.
- README claim, **not verified by me in the source**: a theorem `davenport_heilbronn_strip` / `dh_zero_located`
  (zero in the closed square of half-width 3/64 about 0.808517 + 85.699348 i), from 215 generated "site" theorems
  under `hunts/rung3_ball_production/`, standard axioms only, kernel replay 7 h 17 min.
- Use for us: a design reference and a cost warning. Their route bounds ‖f‖ from below on the whole boundary
  (hundreds of kernel-checked cells). The plan's Newton route (`exists_unique_zero_of_deriv_approx`) needs
  evaluations at the centre plus one sup bound, which should be far cheaper; but M4 as analysed in 6c(c) needs a
  boundary lower bound once, at one zero, so the boundary-cell technique may still be needed there unless
  `norm_sub_sub_mul_le` gives it from the Newton data.
- Not a dependency: other pin, and the files that matter beyond P1 are specific to DH.

### 6e. What I could not refute, and what stays open

- No statement in sections 1a/1b turned out false. The errors found are: the MIT-header claim (P1), the F1.2
  threshold (12.37 instead of 12.36), and omissions (Hurwitz at tag `v4.34.0-rc2`, `simultaneous_dirichlet`,
  zeta-lab, the `m ≠ 0` hypothesis of I3, `implemented_by` in P3).
- Everything is text-level. For I1 in particular: 273,212 AI-written lines, 0 forbidden tokens in the source,
  no build and no axiom audit by anyone on our side. M5 stays [L] until that is done, as the plan says.
- I8 (Deligne): I could not check the chain into Stacks. Treat as an unverified external claim.
- Not rechecked: session estimates, `LeechEncl.lean`, TauCeti's cache service, OEIS, licence terms of data
  sites, the two arXiv papers' content, the scout's claims on FloatLib/PseudoPrimeLean design.
- GitHub contents were read on 16 Dec 2026 between 14:55 and 15:30 CET; `main` branches move.

Verification requested: Xav, or an agent other than the planner and me, should confirm 6c (the M4 argument and
the M2d error budget) before `ROADMAP_LEECH.md` is changed.
