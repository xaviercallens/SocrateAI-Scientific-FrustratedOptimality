# ROADMAP_LEECH — Lean formalisation of the Leech track (L1, L2, L3, LeechZeros, S1/S2/U1)

Written 16 Dec 2026 by the planner agent. This file only plans: nothing was compiled for it. Every Mathlib name
below was found by `grep` in the local sources (paths in section 1). A name is "present" only in that sense. It has
not been type-checked in a proof yet. Tiers follow `AGENTS.md`. This file promotes nothing.

## 0. What a Lean proof has to reproduce

| Python certificate | Claim | Ingredients a Lean proof needs |
|---|---|---|
| `experiments/F1_leech_zeros/leech_zeta.py` | a(n) = (65520/691)(σ₁₁(n) − τ(n)); a(1..3) = 0, 196560, 16773120 | definition of a(n), exact integer evaluation |
| `certify_dominance.py` (F2, LL-8) | Z(s) ≠ 0 for Re s ≥ 13.412 (margin 0.016025 out of 18.03) | a(n) ≥ 0, Z(σ₀) enclosed by `zeta(σ₀) zeta(σ₀−11)` (Arb) minus a truncated L(Δ, σ₀), tail by **Deligne** (\|τ(n)\| ≤ 2n⁶) |
| `certify_Z.py`, `certify_1000.py` (F1, F1-bis, F5) | exactly one zero in each of 51 squares (half-side 10⁻²…10⁻⁴) | ζ(s), ζ(s−11) at Re(s−11) ≈ 1.0–1.7, Im up to 1000 (Arb `acb.zeta`); L(Δ, s) with Deligne tail; argument principle along 4·K boundary balls |
| `F8_decisive/A3_leech_sup` | sup Re ρ ∈ [12.926341700473371443…143, …569] | Euler product of L(Δ) (Mordell), Deligne, Kronecker (Hardy–Wright Thm 444), Hurwitz, Krawczyk, N = 300000 |

Two points change the plan relative to these scripts.

1. **Deligne is not needed for M1–M2, and Hecke's exponent 6 is enough for M3.** The identity
   E₁₂ − E₆² = (762048/691)·Δ (both sides lie in M₁₂ and have constant term 0, so they lie in S₁₂ = ℂΔ) gives, for every n ≥ 1,

       τ(n) = (65/756) σ₁₁(n) + (691/756) σ₅(n) − (691/3) Σ_{k=1}^{n−1} σ₅(k) σ₅(n−k),
       a(n) = (260/3)(σ₁₁(n) − σ₅(n)) + 21840 Σ_{k=1}^{n−1} σ₅(k) σ₅(n−k).

   Checked here (Fractions, `python3 -I`, 1 s): equal to (65520/691)(σ₁₁ − τ) with τ taken from q∏(1−qⁿ)²⁴ for n ≤ 40,
   and a(2) = 196560, a(3) = 16773120, a(4) = 398034000. This formula makes **a(n) ≥ 0 obvious** (σ₁₁ ≥ σ₅), so the
   F2 argument does not need the lattice interpretation. It also gives the elementary bound a(n) ≤ 259·n¹¹ (σ_k(n) ≤ 2n^k
   for k ≥ 2, and the convolution is ≤ n·(n/2)¹⁰·4). The sharp constant is ≥ a(2)/2¹¹ = 95.98, which is the maximum of
   a(n)/n¹¹ for n ≤ 700.
2. **Junk-value trap (same kind as LL-4).** `LSeries f s` is a `tsum`, and a `tsum` is 0 when the series does not
   converge. A statement `LSeries a s = 0` is therefore satisfied trivially wherever the series diverges. Every Lean
   milestone below must also prove `LSeriesSummable a s` on its region. F1.1 and F1.2 live in Re s > 12, where a(n) =
   O(n¹¹) gives summability (`LSeriesSummable_of_le_const_mul_rpow`). This must be proved and cited next to each zero
   statement, or a future `sorry`-free proof could be vacuous.

## 1. Local Lean environments (found 16 Dec 2026)

| Use | Lean | Mathlib | Path to oleans |
|---|---|---|---|
| **Repo pin** (`lean/lakefile.lean`, `lean-toolchain`) | v4.34.0-rc2 | `85e3a25e006c35636f0e53b0e9296caca2685bc0` | `/mnt/data/home/xavkal/lake_packages/mathlib/.lake/build/lib/lean` (6.0 GB, built; used for the D5/D6 log of 14 Dec) |
| F15 work, openai/math | v4.34.1 | `d13f23b723b8a846827a245b89c10fc7d3f11612` (24 Sep 2026) | `/mnt/data/xdev-cache/lean-env/qfenv/.lake/packages/mathlib/.lake/build/lib/lean` |

Both toolchains are in `/mnt/data/home/xavkal/.elan/toolchains/` (`~/.elan` is a link to it). `/` is 100 % full
(1.4 GB free), so do not run `lake` (it would fetch and build). Write oleans and logs under `/mnt/data`.

### Build recipe (repo pin; one build at a time, ~7 GB RAM; D5D6Uniqueness took 1 min 38 s with `import Mathlib`)

```bash
#!/bin/bash
# lean/lc_leech.sh <file.lean> [Module.Name]   (write this script in the first session; it is not committed yet)
set -u
ulimit -v 16000000              # address-space cap: lean mmaps 6 GB of oleans; 4e6 and 8e6 fail (F15-L lc.sh)
export ELAN_HOME=/mnt/data/home/xavkal/.elan
LEAN=$ELAN_HOME/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean
P=/mnt/data/home/xavkal/lake_packages
LP=$P/mathlib/.lake/build/lib/lean:$P/batteries/.lake/build/lib/lean:$P/Qq/.lake/build/lib/lean
LP=$LP:$P/aesop/.lake/build/lib/lean:$P/proofwidgets/.lake/build/lib/lean:$P/importGraph/.lake/build/lib/lean
LP=$LP:$P/LeanSearchClient/.lake/build/lib/lean:$P/plausible/.lake/build/lib/lean
OUT=/mnt/data/xdev-cache/leech-olean          # our own oleans, outside the repo and outside /
mkdir -p $OUT/FrustratedOptimality
export LEAN_PATH=$LP:$OUT
ARGS=(-DautoImplicit=false --root=/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/lean -j1)
if [ $# -ge 2 ]; then f=$(echo $2 | tr . /); ARGS+=(-o $OUT/$f.olean -i $OUT/$f.ilean); fi
s=$(date +%s)
taskset -c 2,3 nice -n 10 $LEAN "${ARGS[@]}" "$1"; rc=$?
echo "rc=$rc seconds=$(( $(date +%s) - s ))"; exit $rc
```

Notes. (a) `Cli` has no build dir in `lake_packages`. Mathlib library modules do not import it, so it is left out. If
an import error names `Cli`, add the qfenv `Cli` path. (b) Prefer narrow imports (`Mathlib.NumberTheory.LSeries.Basic`,
`Mathlib.NumberTheory.ArithmeticFunction.Misc`, `Mathlib.NumberTheory.ModularForms.LevelOne.GradedRing`, …) over
`import Mathlib`. Loading is faster and uses less memory. (c) Raw `lean` does not check an olean against its source. Run
the final audit as F15-L V3 did: a fresh clone, every module of the chain rebuilt from source, `#print axioms`.
(d) The **qfenv recipe** (Lean 4.34.1, Mathlib d13f23b) is `experiments/F15_night/L/lc.sh` with `--root` changed.
Use it only to reuse openai/math files (Rouché, section 3, M3d). A file must then be proved to compile under
**both** pins, or the repo pin must be moved, which needs Xav's decision.

## 2. What Mathlib has (grep of both builds; identical unless noted)

| Topic | Status | Names / files |
|---|---|---|
| Divisor sums | present | `ArithmeticFunction.sigma` (notation `σ`), `sigma_apply : σ k n = ∑ d ∈ divisors n, d ^ k` (`NumberTheory/ArithmeticFunction/Misc.lean:151`) |
| Dirichlet series | present | `LSeries`, `LSeriesSummable`, `LSeriesSummable_of_le_const_mul_rpow` (`LSeries/Basic.lean:346`), `LSeries_convolution`, `LSeries_mul` (`LSeries/Convolution.lean`), `LSeries_zeta_eq_riemannZeta`, `riemannZeta_ne_zero_of_one_lt_re` (`LSeries/Dirichlet.lean`) |
| ζ, L(χ) | present | `riemannZeta`, `DirichletCharacter.LFunction`, `RiemannHypothesis`, `NumberField.dedekindZeta` (definition and residue only) |
| Δ, η | present | `ModularForm.discriminant` = η²⁴ (`ModularForms/Discriminant.lean`), `discriminant_eq_q_prod`, `discriminant_qExpansion_coeff_one`, `CuspForm.discriminant` |
| Eisenstein q-expansion | present | `EisensteinSeries.E_qExpansion_coeff : (qExpansion 1 (E hk)).coeff m = if m = 0 then 1 else -(2k/B_k)·σ_{k−1}(m)`; Bernoulli values by `decide +kernel` (as for B₄, B₆ in `DimensionFormula.lean:202-206`) |
| Dimension formulas | present | `dimension_level_one`, `CuspForm.rank_eq_one_of_weight_eq_twelve`, `CuspForm.exists_smul_discriminant_of_weight_eq_twelve`, `ModularForm.rank_eq_one_add_rank_cuspForm`, `sturm_bound_levelOne` (`LevelOne/DimensionFormula.lean`) |
| **Δ = (E₄³ − E₆²)/1728** | present, **template for M1b** | `ModularForm.discriminant_eq_E₄_cube_sub_E₆_sq` (`LevelOne/GradedRing.lean`), via `qExpansion_mul`/`qExpansion_pow`, `isCuspForm_iff_coeffZero_eq_zero`, `toCuspForm` |
| Coefficient bounds | present but **not explicit** | `CuspFormClass.qExpansion_isBigO` (Hecke, O(n^{k/2})), `ModularFormClass.qExpansion_isBigO`; the proof uses `qExpansion_coeff_eq_intervalIntegral` and a non-explicit constant from `exists_bound`. Fundamental domain: `ModularGroup.exists_smul_mem_fd` |
| L-function of a modular form | present | `ModularForm.L`, `Λ`, `hasSum_L` (Re s > k/2 + 1 for cusp forms), `isStrongFEPair`, `differentiable_Λ` (`ModularForms/LFunction.lean`) |
| Ramanujan τ as a named function | **absent** | (take `τ n := (qExpansion 1 CuspForm.discriminant).coeff n`) |
| Hecke operators on modular forms, multiplicativity of τ, Euler product of L(Δ) | **absent** | `HeckeRing/Defs.lean` is the abstract Hecke ring only |
| Deligne / Ramanujan–Petersson | **absent** (out of reach) | always an explicit hypothesis |
| Theta series of a lattice, multi-dim Poisson, Leech lattice, Golay code | **absent** | 1-D Jacobi θ only (`ModularForms/JacobiTheta/*`) |
| Jacobi r₂ / r_{A2} formula, ideal counting by norm | **absent** | `three_pid` (`NumberField/Cyclotomic/PID.lean`), Eisenstein integers in `FLT/Three.lean`, `SumTwoSquares.lean` (Fermat's two squares only) |
| Argument principle, winding number, Rouché | **absent** from Mathlib | **present in openai/math** (Lean 4.34.1): `OAI.DefocusingNLS.rectangle_rouche : RectangleRouche` (proved, for the fixed rectangles [−1/32, 8]×[−V, V]; `/mnt/data/xdev-cache/openai-math-src/repo/lean/OAI/MathematicalPhysics/DefocusingNLS/Certificates/RectangleRouche.lean`) |
| Banach fixed point | present | `ContractingWith.fixedPoint` (`Topology/MetricSpace/Contracting.lean`) |
| Euler–Maclaurin | **absent** | `NumberTheory/AbelSummation.lean` is the starting point |
| Kronecker (simultaneous approximation), Hurwitz on zeros of limits | **absent** | ("Kronecker" in `InfinitePlace/Embeddings.lean` is the roots-of-unity theorem) |
| Verified interval arithmetic | **absent** from Mathlib | external: LeanCert (reservoir `alerad/LeanCert`, real exp/log, version and Lean-pin compatibility unknown), FloatLib (arXiv 2609.19352); not installed locally. `Real.exp_bound`, `Real.cos_bound`, `Real.sin_bound` in Mathlib allow hand-made rational enclosures |

Literature status of the Leech formalisation itself: the dimension-24 sphere-packing formalisation was reported done in 2026
(EPFL news, IEEE Spectrum). The public `Sphere-Packing-Lean` repository's top-level listing shows only dimension 8.
It is not known whether a Leech lattice definition or θ_Λ = E₁₂ − (65520/691)Δ exists there. **To check (web, by
reading)** before M5.

## 3. Milestones and dependency graph

```
M0 build recipe ─┐
                 ├─> M1 a(n) by σ-formula, a_small, a ≥ 0, a ≤ 259 n¹¹, summable Re s>12 ──┬─> M2a no zero Re s ≥ 14
                 │                                                                       ├─> M2b no zero Re s ≥ 27/2
                 │                                                                       ├─> M2c/M2d 13.42 / 13.412 (F2 exact) <─ R1 (rpow enclosures)
                 │                                                                       └─> (LeechZeros.a replaced: human gate)
                 ├─> M1b τ := coeff of Δ; 691·a(n) = 65520(σ₁₁ − τ)  [template GradedRing.lean] ──> M2e explicit Hecke |τ(n)| ≤ K₆ n⁶
                 │                                                                                         │
                 │        R1 rational enclosures of exp/log/cos/sin, n^{-s} ─────────────┐                 │
                 │        R2 explicit Euler–Maclaurin for ζ(w), Re w > 0 ────────────────┼─> M3 F1.1: one certified zero
                 │        R3 zero existence: Kantorovich (Banach) or Rouché (openai/math)─┘        │
                 │                                                                                 ├─> M3' 51 zeros (F1-bis, F5), F6 lower bound 12.6864
                 │                                                                                 └─> M4 F1.2 infinitely many  <─ Kronecker + Hurwitz (absent)
                 ├─> M5 θ_Λ = E₁₂ − (65520/691)Δ: a(n) counts Leech vectors (meaning of Z)   [huge; check dim-24 project]
                 ├─> M6 F8 sup Re ρ bracket  <─ Euler product of L(Δ) (Hecke ops, absent) + Deligne as hypothesis + Kronecker + Hurwitz
                 └─> L1 = S1 r_{A2} = 6 Σ χ₋₃  ──> L2 = S2 A2 energy = 6 a^{-s/2} ζ L(χ₋₃)  ;  U1 Montgomery (separate)
```

Estimates are in agent sessions (one session = a few hours, builds run one at a time).

| id | Statement (Lean) | Depends on | Mathlib status, missing lemmas | Estimate | Unblocks |
|---|---|---|---|---|---|
| **M0** | build recipe of §1 runs on a 10-line test file (`import Mathlib.NumberTheory.LSeries.Basic`, one `example`) | — | all present | 0.1 | everything |
| **M1** | new file `LeechCoeff.lean`: `a3 n : ℕ := 260 * (σ 11 n - σ 5 n) + 65520 * ∑ k ∈ Finset.Ioo 0 n, σ 5 k * σ 5 (n - k)`, `leechCoeff n : ℂ := a3 n / 3`; `a3 1 = 0 ∧ a3 2 = 589680 ∧ a3 3 = 50319360` (`decide`); `σ 5 n ≤ σ 11 n`; `leechCoeff n` real and ≥ 0; `‖leechCoeff n‖ ≤ 259 * n^11`; `LSeriesSummable leechCoeff s` for `12 < s.re` | M0 | missing only small lemmas: `σ k n ≤ 2 n^k` (k ≥ 2; Σ_{d∣n}(n/d)^k ≤ n^k(1+Σ 1/(d(d−1)))), convolution bound | 0.5–1 | M2a–d, the definition that replaces `LeechZeros.a` (human gate), the F1.0 check `a_small` |
| **M1b** | `tau n := (qExpansion 1 CuspForm.discriminant).coeff n`; `(691:ℂ) * leechCoeff n = 65520 * (σ 11 n - tau n)` for n ≥ 1; `tau 2 = -24`, `tau 3 = 252` | M1 | template `discriminant_eq_E₄_cube_sub_E₆_sq` with E₁₂, E₆² (needs `bernoulli 12 = -691/2730` by `decide +kernel`, coefficient 1 of E₁₂ − E₆² = 65520/691 + 1008 = 762048/691) | 1–2 | the docstring of `LeechZeros.a` becomes a theorem; the normalisation used in F1, F2, F8 (Z = c(ζζ − L(Δ))) proved via `LSeries_convolution` + `ModularForm.hasSum_L` (+0.5) |
| **M2a** | `∀ s, 14 ≤ s.re → LSeries leechCoeff s ≠ 0` | M1 | rational only: need Σ_{n≥3} a(n)(2/n)¹⁴ < 196560. With N = 10: finite part 112623, tail 2¹⁴·259·Σ_{n>10} n⁻³ ≤ 21217, margin 62720. Tail by telescoping 1/((n−1)n(n+1)). (2/n)^σ ≤ (2/n)^14 for σ ≥ 14 | 0.5–1 | F2-weak in Tier A (proposed); method template for M2b–d |
| M2b | same with `27/2 ≤ s.re` | M2a | N = 20: finite 172989, tail ≤ 22365, margin 1206 (0.6 %): needs rational bounds of √n for n ≤ 20 | 1 | — |
| M2c / M2d | `13.42 ≤ s.re` (N = 200, margin 981) / `13.412 ≤ s.re` (N = 600, margin 23 out of 196560, 1.2·10⁻⁴) | M2b, R1 | needs certified rational enclosures of (2/n)^{13.412}, n ≤ 600, to relative 10⁻⁵. Alternative route with a much smaller N: M1b + M2e + R2 on the real axis (ζ(2.412) by Euler–Maclaurin, L(Δ, 13.412) with Hecke tail) | 2–4 | **F2 exactly as certified (13.412) in Lean** for the σ-formula series; with M5, for the Leech Epstein zeta |
| M2e | explicit Hecke bound `‖tau n‖ ≤ K₆ * n^6` (expected K₆ ≈ 1.2 from sup_{𝒟} y⁶\|Δ\| ≤ 0.0021, y = 1/n in `qExpansion_coeff_eq_intervalIntegral`) | M1b | explicit sup of y⁶\|Δ\| on 𝒟 from `discriminant_eq_q_prod` (\|Δ\| ≤ e^{−2πy}·exp(24Σe^{−2πny}), y ≥ √3/2), invariance of y⁶\|Δ\| (`petersson_slash` / slash invariance), `exists_smul_mem_fd`; an explicit version of `qExpansion_coeff_isBigO_of_norm_isBigO` | 3–5 | M3 (tail of L(Δ,s) at Re s ≈ 12.4 is then ~N^{−5.4}); replaces Deligne in every Re s > 12 tail (F1, F5, F8 tails use Deligne today) |
| R1 | rational enclosures: exp, log n, cos, sin on rationals; then n^{−s} for complex rational s | — | `Real.exp_bound`, `Real.cos_bound`, `Real.sin_bound`, `Real.log` bounds via `exp`; kernel-checkable arithmetic (`decide`/`norm_num` on ℚ). LeanCert if it builds on our pin (check its toolchain first) | 3–5 | M2c/d, M3 |
| R2 | explicit Euler–Maclaurin: for Re w > 0, w ≠ 1, \|ζ(w) − (Σ_{n<N} n^{−w} + N^{1−w}/(w−1) + N^{−w}/2 + …)\| ≤ explicit | — | absent; start from `AbelSummation.lean` and `zeta_eq_tsum_one_div_nat_cpow`; analytic continuation to Re w > 0 needs identity theorem plus the Mathlib definition of `riemannZeta` | 3–5 | M3 (ζ(s−11) at Re ≈ 1.38) |
| R3 | zero existence in a disk from \|f(s₀)\|, f′(s₀) and a bound on \|f″\|: Newton–Kantorovich via `ContractingWith.fixedPoint` + Cauchy estimates (`Complex.norm_deriv_le_of_forall_mem_sphere_norm_le`). "Exactly one" by adapting openai/math `rectangle_rouche` by an affine change of variable (qfenv pin) | — | Banach present; Rouché only in openai/math | 2–3 | M3, M3' |
| **M3** | `leech_zeta_has_zero_beyond_abscissa` (F1.1) **and** `LSeriesSummable` at that zero | M1b, M2e, R1, R2, R3 | — | 3 (after R1–R3) | F1 → Tier A proposed; with automation, F1-bis, F5 (51 zeros, one certificate file each), F6 lower bound 12.6864 (LL-12) |
| M4 | F1.2 (zeros of height > T with Re > 12.36) | M3 | Bohr almost periodicity: multi-dimensional Kronecker and Hurwitz absent | 8–15 | paper claim "infinitely many zeros beyond the abscissa" |
| M5 | `leechCoeff n = #{x ∈ Λ₂₄ : ‖x‖² = 2n}` | M1b | Leech lattice (Golay code), evenness and unimodularity, theta modularity (multi-dim Poisson; F15-L did shifted Poisson for f_α in 2-D) — all absent | ≥ 20, or import the dim-24 project if it has it | the *meaning* of every Leech result; until done, cite [L] (classical; [Steu07, eq. (5)]) and state the Lean theorems for the explicit Dirichlet series |
| M6 | F8 bracket sup Re ρ ∈ [12.92634…143, …569] | M1b, M2e, M4 tools | Euler product of L(Δ) (Hecke operators / Mordell absent), Deligne as explicit hypothesis `hDeligne : ∀ p prime, \|τ p\| ≤ 2 p^{11/2}`, Kronecker, Hurwitz, Krawczyk in Lean | ≥ 25 | C3/F8 in Tier A conditional on Deligne |
| **L1 = S1** | `rA2_eq_six_sum_divisors` | M0 | absent: no r₂ or ideal counting. Elementary route: ℤ[ω] PID (`three_pid` or a hand-written Euclidean algorithm on ℤ[ω]), split / inert / ramified primes by p mod 3, multiplicativity of r/6. Sanity check by `decide` for n ≤ 50 first (cheap) | 6–10 | L2, D5 for the physical energy, paper A2 claims |
| L2 = S2 | `a2Energy_hasSum` | L1 | `LSeries_convolution`, `DirichletCharacter.LFunction` = LSeries for Re > 1, rearranging ℤ²∖0 by norm fibres (`HasSum.sigma`, `tsum_fiberwise`), real cpow algebra for a2Scale | 2–3 | D5 stated on the lattice sum itself |
| U1 | Montgomery 1988 | — | absent; θ-function inequalities on the reduced domain | ≥ 10 | outside the Leech track |
| L3 | = M3 + M3' (+ M4, M6 for the full story) | | | | GOAL row L3 |

Rough total for "F1, F2, F5 in Lean, conditional only on the classical M5 identity": M1 + M1b + M2a–e + R1–R3 + M3
≈ 20–30 sessions. The first 3 sessions (M1, M2a, M1b) already give a Tier-A-proposed F2-weak (Re s ≥ 14) and the
normalisation lemma.

### 3a. Status (updated 16 Dec 2026, night; statements in the table above unchanged)

Every "done" row below is at **proposed tier A (awaiting review)**; nothing is promoted here (AGENTS.md rule 3).
"Verified" means an independent agent rebuilt from a fresh clone, audited axioms and ran mutants (verdict file
named). External kernel replay of all built Leech oleans with `leanchecker`: `lean/LEECH_KERNEL_REPLAY.md` (`7d0faf8`):
10/10 main-pin modules and lean-m5 `Bridge`, `BridgeZero` rc=0, axioms within [propext, Classical.choice, Quot.sound].

| id | Status | Where (commit, file, verdict) |
|---|---|---|
| M0 | done | `lean/lc_leech.sh` |
| M1, M2a | done, verified | `5879e50`, `7fe503f`; `LeechCoeff.lean`; `a3b9cce` accept_with_notes |
| M1b, M2b | done, verified | `dbc4fb5`, `aa4f9cc`; `LeechTau.lean`, `LeechM2b.lean`; `b1e9cc9` accept_with_notes |
| M1c (normalisation Z = (65520/691)(ζ(s)ζ(s−11) − L(τ,s)), Re s > 12) | done, verified | `5b0cdec`; `LeechZeta.lean`; `LEECH_M2e_VERIFY.md` accept_with_notes |
| M2e (‖τ n‖ ≤ (6/5) n⁶) | done, verified | `343e96f`; `LeechHecke.lean`; `561e1bc` accept_with_notes |
| R1 (rational enclosures) | done, verified | `91d8550`; `LeechEncl.lean`; `LEECH_M3_VERIFY.md` (`ec32367`) accept_with_notes |
| R2 (Euler–Maclaurin) | done, verified | `ae29c85`; `LeechEM.lean`; `LEECH_M3_VERIFY.md` accept_with_notes |
| R3 (zero existence in a disk) | done, verified | `2e4574d`; `LeechZeroExist.lean`; `LEECH_M3_VERIFY.md` accept_with_notes |
| M2c | superseded by M2d | — |
| **M2d** (no zero for Re s ≥ 13.412 = 3353/250) | done, verified | `77fb60a`; `LeechM2d.lean` (one-point certificate at σ₀ = 13.412, 30 terms); `8c703fa` accept |
| **M3** (F1.1: one zero with 12.384 < Re s < 12.385, 23.3299 < Im s < 23.3300, `LSeriesSummable` there) | done, verified | `0da5c8b` (+ `6bf8429` comments); `LeechZero1.lean`; `cd9dfb2` accept_with_notes |
| **M5** (`leechCoeff m` = number of Leech vectors of norm 2m, m ≥ 1) | done in the second package `lean-m5/` (Lean 4.36.0, TauCeti `d91980bd`), verified with notes | `60fcc94`; `lean-m5/LeechM5/Bridge.lean`, `BridgeZero.lean`; `905ba34` accept_with_notes (`lean-m5/BRIDGE_VERIFY.md`) |
| M3′ (51 zeros, F6 lower bound) | done in disk form (51/51, plus F6), verified | `25cfc35`, `3f73b0e`; `LeechZeros51.lean`; `LEECH_M3P_VERIFY.md` (`e3b1bd1`) confirmed; squares form not claimed (Xav's choice) |
| M4 (F1.2, infinitely many zeros beyond the abscissa) | **open** | route of `LEECH_TOOLS.md` §2 not yet checked by anyone; scout candidate (Bohr almost periodicity, compiled in scratch, not in the library, no tier) in `LEECH_M4_SCOUT.md` (`d4341e5`) |
| M6 (F8 bracket of sup Re ρ) | **open** | — |
| L1 = S1, L2 = S2, U1 | **open** | — |
| Human gates | **partly closed 2026-12-17** (`LL.md`, LL-14) | tier A granted by Xav for M1–M5, R1–R3, M3′; Xav read the definitions at the top of `lean-m5/verify/Ground.lean`; `LeechZeros.a := leechCoeff` decided and done (`18f21eb`, verified `lean/LEECH_F1_VERIFY.md`). Still open: pin policy (M5 lives on a second pin) |

## 4. First milestone (one sequential session): M0 + M1 + M2a

New file `lean/FrustratedOptimality/LeechCoeff.lean` (namespace `FrustratedOptimality.Leech`). Do **not** edit
`LeechZeros.lean`. Replacing its `sorry` definition by `leechCoeff` is a statement change and goes to Xav (GOAL gate 2).

1. M0: write `lean/lc_leech.sh` (§1), compile a 3-line test file. Expected time under 2 min.
2. `a3`, `leechCoeff`, `a_small'` by `decide` (fall back to `norm_num [ArithmeticFunction.sigma_apply, Nat.divisors]`
   or `decide +kernel`); `σ 5 n ≤ σ 11 n` (termwise `d^5 ≤ d^11`).
3. `sigma_le_two_mul_pow (hk : 2 ≤ k) : (σ k n : ℝ) ≤ 2 * n^k`, the convolution bound, then
   `norm_leechCoeff_le : ‖leechCoeff n‖ ≤ 259 * (n:ℝ)^11`, then `leechCoeff_summable (hs : 12 < s.re)` via
   `LSeriesSummable_of_le_const_mul_rpow`.
4. M2a: `leech_zeta_ne_zero_of_fourteen_le_re`. Write it as ‖Z(s)‖ ≥ 2^{−σ}(196560 − Σ_{n≥3} a(n)(2/n)^σ), with
   (2/n)^σ ≤ (2/n)^{14}, a finite sum n = 3..10 by `norm_num` (exact rationals), and the tail
   Σ_{n>10} n⁻³ ≤ 1/(2·10·11) by telescoping.
5. `#print axioms` for every theorem (expected `[propext, Classical.choice, Quot.sound]`; `decide +kernel` adds
   nothing, `native_decide` would add `Lean.ofReduceBool` and is **forbidden**). Commit `E<id>: … — proposed tier A
   (awaiting review)` and ask for verification.

Stop rule: if steps 1–3 take more than 60 % of the session, commit M1 alone and leave M2a for the next session.

## 5. Open questions for Xav (gates)

- Replace `LeechZeros.a` (sorry) with `leechCoeff` (σ-formula) or with (65520/691)(σ₁₁ − coeff Δ)? Both are equal once M1b is done. The σ-formula is computable, so `a_small` becomes `decide`.
- Allow a second pin (qfenv, Lean 4.34.1) for the openai/math Rouché files, or move the repo pin?
- Lean statements about the explicit Dirichlet series are Tier A. The identification with the Leech Epstein zeta stays
  [L] until M5. Wording for the paper: "Lean-verified for Σ a(n) n^{−s} with a(n) given by (σ-formula), which equals
  the Leech theta coefficients by the classical identity θ_Λ = E₁₂ − (65520/691)Δ".

Sources read: `lean/*.lean`, `lean/README.md`, `LL.md`, `program/GOAL.md`, `program/LOOP.md`,
`experiments/F1_leech_zeros/{leech_zeta,certify_Z,certify_dominance}.py`, `experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md`,
`experiments/LIT_REVIEW_2026-12/REPORT.md` (I3, I4), Mathlib sources at both pins (grep), openai/math `RectangleRouche*.lean`.
Web (read online, not stored): Reservoir page for LeanCert; arXiv 2609.19352 (FloatLib, abstract); EPFL news on
the sphere-packing formalisation; GitHub page of `thefundamentaltheor3m/Sphere-Packing-Lean` (top-level listing only).
