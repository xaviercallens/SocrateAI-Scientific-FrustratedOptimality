# LEECH_M2D_VERIFY — independent verification of `LeechM2d.lean` (commit 77fb60a)

Verifier agent (Claude Code), 16 Dec 2026. I wrote none of the verified files.

## Verdict: accept — proposed tier A (awaiting review)

The main theorem says what the producer reports. It rebuilds from a fresh clone, uses only the axioms
`propext, Classical.choice, Quot.sound`, and has no junk-value loophole. My own Arb computation gives the
same numbers as the producer. All 4 mutants fail, and the positive control passes. This file promotes no
tier; that is a human decision.

## 1. Fresh-clone rebuild

I cloned HEAD 77fb60a into `/mnt/data/xdev-cache/leech-olean/verifyM2d/clone` and built with `ROOT=<clone>/lean`.
The build script `verifyM2d/lc_v.sh` is `lean/lc_leech.sh` with one change, `OUT=verifyM2d/olean`, so no
earlier project olean can be picked up. Mathlib and the other packages are the existing pinned oleans and
were not rebuilt. One Lean process ran at a time (taskset -c 2,3, nice 19).

| Module | rc | seconds |
|---|---|---|
| LeechCoeff | 0 | 17 |
| LeechZeroExist | 0 | 14 |
| LeechEM | 0 | 27 (the known informational "Try this: ring_nf") |
| LeechEncl | 0 | 31 |
| LeechTau | 0 | 35 |
| LeechZeta | 0 | 7 |
| LeechHecke | 0 | 16 |
| LeechZero1 | 0 | 105 |
| LeechM2b | 0 | 51 |
| LeechM2d | 0 | 19 |

The commit only adds 4 new files: `LeechM2d.lean`, the log, the budget file and the budget script. No
existing module is modified, and `LeechZeros.lean` is unchanged since the initial commit. A grep of
`LeechM2d.lean` and `LeechM2b.lean` for `sorry native_decide axiom opaque unsafe implemented_by extern
admit ofReduceBool set_option macro elab syntax notation initialize run_cmd` finds one hit: the header
comment that says "no `native_decide`". `certificate_ok` is closed by `decide +kernel`. An environment
sweep in `verifyM2d/Audit.lean` covers the 39 constants under `FrustratedOptimality.M2d`: none is an
axiom, an opaque, an unsafe definition, or `implemented_by`.

### #print axioms (verbatim, from `verifyM2d/Audit.lean` on the fresh build)

```
'VerifM2d.restated' depends on axioms: [propext, Classical.choice, Quot.sound]
'VerifM2d.av2' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_3353_div_250_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.leech_LSeries_ne_zero_of_13_412_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M2d.certificate_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.certificate_values' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_Z_sigma0_lt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.mem_zBall_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.term_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_LSeries_real' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.norm_term_le_shift' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.two_cpow_neg_w0' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.w0_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M2d.w0_add' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## 2. Reading of the statement

- The `pp.all` form is `∀ {s : Complex}, (3353 : ℝ) / 250 ≤ Complex.re s → LSeries FrustratedOptimality.Leech.leechCoeff s ≠ 0`.
  `3353/250` is real division, so it equals 13.412 exactly. The half-plane is closed (≤), which is the
  intended claim and not a weaker one. The corollary's `13.412` is the exact real `OfScientific` literal.
- `LSeries` is Mathlib's `∑' n, term f s n`. Mathlib's `tsum` of a non-summable family is 0, so in that
  case "≠ 0" would be false, not vacuously true. Here the series is summable anyway (`Re s ≥ 13.412 > 12`),
  so no junk value is involved. My restatement `VerifM2d.restated` writes the σ-formula out
  (`av n = (260(σ₁₁ n − σ₅ n) + 65520 Σ_{0<k<n} σ₅ k σ₅ (n−k)) / 3`, equal to `leechCoeff` by `rfl`). It proves
  `Summable (‖term av s ·‖) ∧ LSeries av s ≠ 0` for every `s` with `13.412 ≤ s.re`. Also `av 2 = 196560`.
- Proof route, checked by hand: a(n) ≥ 0 and a(1) = 0. For n ≥ 2 and σ ≥ σ₀, n^{−σ} ≤ n^{−σ₀}·2^{σ₀−σ}. So
  ‖Z(s)‖ ≥ 2^{−σ}(2a(2) − 2^{σ₀}Z(σ₀)), and the only numerical input is 2^{σ₀}Z(σ₀) < 393120. In Lean,
  `norm_term_le_shift` handles n = 1 through `a3_small.1` and n ≥ 3 through `rpow_le_rpow`. The 2^{σ₀} in
  the certificate is obtained as 2^{11}/2^{−w}, with a lower bound on the ball for 2^{−w}. That is the
  safe direction.
- As the producer states, this is about the σ-formula series. Its link to the Leech lattice is M5, a
  separate milestone.

## 3. Independent numerics (my own code, `verifyM2d/num/chk.py`, python-flint 0.9.0, 200 bits; tier B material)

- a3(n) comes from the Lean definition, with the convolution computed by `fmpz_poly`. τ(n) comes from
  q·(Jacobi cube)^8. Both go up to n = 20000. The identity 691·a3(n) = 3·65520·(σ₁₁(n) − τ(n)) holds
  exactly for every n ≤ 20000. a(1), a(2), a(3) = 0, 196560, 16773120. All a3(n) ≥ 0 and divisible by 3.
- Z(σ₀) by the direct sum Σ_{n≤20000} a(n) n^{−σ₀}, with the tail bounded by the Lean-proved a(n) ≤ 259 n¹¹
  (no Deligne): **36.051 ± 1.7·10⁻⁴**.
- Z(σ₀) = (65520/691)(ζ(σ₀)ζ(σ₀−11) − L(Δ,σ₀)), with τ up to 20000: **36.0510426120978 ± 5·10⁻¹⁴**. The
  producer's reference is 36.05104261210. Its Lean-formula centre is 36.0510426120102, which differs by
  9·10⁻¹¹ and lies inside the producer's 1.5·10⁻⁶ budget.
- 2a(2)·2^{−σ₀} = 393120·2^{−σ₀} = **36.0670678867880**. Margin = **0.01602527469**. 2^{σ₀}Z(σ₀) =
  392945.329411 < 393120.
- The Deligne-free direct sum alone gives Z(σ₀) < 36.0513, which is below 36.0671. So the inequality
  holds without Deligne.
- The threshold is nearly sharp for this method. The margin is −0.0532 at 13.408 and −0.1940 at 13.40.
  At 13.42 it is +0.1521, which matches the M2c column of the budget.
- I reran the producer's `leech_m2d_budget.py` in the clone. The output is identical to
  `LEECH_M2D_BUDGET.md`: margin 0.016025, propagated error 1.475·10⁻⁶, ratio 1.086·10⁴.

## 4. Mutants (files in `verifyM2d/mut/`, built against the fresh oleans, log `verifyM2d/mut.log`)

| mutant | change | result |
|---|---|---|
| M1 | threshold 13.40 (3350/250, w = 600/250 throughout) | rc=1, kernel rejects `certificate_ok` (l. 110) |
| M2 | threshold 13.408 (3352/250, w = 602/250) | rc=1, kernel rejects `certificate_ok` (l. 110) |
| M3 | wrong a(2): `certOK` constant 2·196000 = 392000 | rc=1, kernel rejects `certificate_ok`, plus a downstream type mismatch |
| M4 | τ tail of L(Δ, σ₀) dropped (`num := 6` → `0`) | rc=1, `mod_cast` fails (l. 85), `mem_zBall_real` fails |
| P1 (control) | 393120 → 392960 everywhere (inside the margin) | rc=0, whole file builds |

## Notes (not blocking)

- `LeechM2d` is not imported by the root `FrustratedOptimality.lean`, so a root build does not check it.
- The rows M2c/M2d in `ROADMAP_LEECH.md` and `LEECH_TOOLS.md` (the N = 600 / margin 23 route) are out of
  date. I did not edit them.
- The `LeechM2b` import looks unused: `norm_term_eq` comes from Mathlib, and no M2b lemma is named in the
  file. It costs about 51 s of build time and is otherwise harmless.
