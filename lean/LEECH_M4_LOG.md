# LEECH_M4_LOG — infinitely many zeros of `LSeries leechCoeff` just right of Re s = 12

Producer: Claude Code, 16 Dec 2026, 22:18–22:30 CET. File: `lean/FrustratedOptimality/LeechM4.lean`
(namespace `FrustratedOptimality.M4`, imports `Mathlib`, `FrustratedOptimality.LeechZero1`,
`FrustratedOptimality.LeechM2d`). **Nothing here is accepted: proposed tier A (awaiting review).**

Attribution: that ζ(s; L24) has infinitely many zeros in 12 < Re s < 12 + δ is a theorem of Nakamura and
Pańkowski (J. Math. Anal. Appl. 433 (2016), Cor. 1.6 and remark). The method (one zero + Bohr almost
periodicity) is Bohr 1922 / Davenport–Heilbronn 1936. What this file adds is a Lean proof, at our pin, for the
σ-formula series `leechCoeff`, with the minimum-modulus criterion of `LeechZeroExist.lean` in place of Rouché and
homogeneous pigeonhole in place of Kronecker.

## Steps

1. 22:18 Read the scout (`LEECH_M4_SCOUT.md`, commit d4341e5), M3 statements (`LeechZero1.lean:883`),
   `exists_zero_of_approx_on_sphere` (`LeechZeroExist.lean:77`), M2d (`LeechM2d.lean:292`), frozen F1.2
   (`LeechZeros.lean:36`, read only). Scout code extracted from §4: sha256 `51cf3285…38bf3`, equal to the hash in
   the scout commit.
2. 22:20 Budget dry run (`LEECH_M4_BUDGET.md`, `leech_m4_budget.py`): route checked on paper, factor 3 margin
   available for ρ ∈ {5e−4, 1e−3, 5e−3, 1e−2}; kill rule not fired. Commit e9d6787.
3. 22:21 `LeechM4.lean` = scout code (namespace renamed `M4Scout` → `FrustratedOptimality.M4`, one docstring
   reworded) + four new Leech corollaries (below). Build 1 with in-file `#print axioms`: rc=0, 56 s, no warning.
4. 22:22 In-file `#print axioms` removed (Leech modules keep them out of the library); rebuild rc=0, 55 s,
   olean written to `/mnt/data/xdev-cache/leech-olean/FrustratedOptimality/LeechM4.olean`. Separate check file
   importing the module: `#print axioms` on all 10 theorems, rc=0, 11 s (output below).
5. 22:23 Mutants (scratch copies of the module, each should fail):
   - `M4mut1`: main theorem with `12.384 < s.re` instead of `12.384 - δ < s.re` → rc=1, `linarith failed`
     (the proof only gives |Re s − Re z0| < δ).
   - `M4mut2`: coarse theorem with `T + 1 < s.im ∧ s.im < T + 2` → rc=1, type mismatch (the heights are not
     controlled from above).
6. 22:25 `leanchecker -v FrustratedOptimality.LeechM4` (4.34.0-rc2, PATH set to the pin toolchain as in
   `LEECH_KERNEL_REPLAY.md`, cores 1–6, nice 19, ionice -c3, ulimit -v 20 GB): rc=0, 13 s. Imports trusted.

Hosted provers: not called this session (the scout's calls in d4341e5 produced nothing usable, and every lemma
here compiled on the first try). All Lean runs: one process at a time, MemAvailable ≈ 20.9 GB before each.

Hashes: `LeechM4.lean` sha256 `8523fd328f4c3196e92d0b6a896c19660381f726d3efbb9cc760ead8ca505aeb`;
`LeechM4.olean` sha256 `0e9947309a1ad623b38ee6d833a99062309dd969553b19fb06c44896d56de125`.
Grep of the file for `sorry`, `admit`, `native_decide`, `axiom `, `opaque`, `unsafe`, `implemented_by`,
`set_option`: 0 hits.

## Statements (verbatim)

```lean
theorem leech_LSeries_zeros_near_M3_unbounded {δ : ℝ} (hδ : 0 < δ) (T : ℝ) :
    ∃ s : ℂ, T < s.im ∧ 12.384 - δ < s.re ∧ s.re < 12.385 + δ ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s

theorem leech_LSeries_zeros_unbounded_fine (T : ℝ) :
    ∃ s : ℂ, T < s.im ∧ 12.383 < s.re ∧ s.re < 12.386 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s

theorem leech_zeta_infinitely_many_zeros_beyond_abscissa_leechCoeff :
    ∀ T : ℝ, ∃ s : ℂ, 12.36 < s.re ∧ T < s.im ∧ LSeries leechCoeff s = 0

theorem leech_LSeries_zeros_infinite :
    {s : ℂ | 12.383 < s.re ∧ s.re < 12.386 ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s}.Infinite

theorem leech_LSeries_zeros_unbounded (T : ℝ) :
    ∃ s : ℂ, 12.36 < s.re ∧ s.re < 12.41 ∧ T < s.im ∧ LSeries leechCoeff s = 0 ∧
      LSeriesSummable leechCoeff s

-- general part (no Leech content)
theorem exists_pow_near_one {N : ℕ} (w : Fin N → ℂ) (hw : ∀ i, ‖w i‖ = 1) {η : ℝ} (hη : 0 < η) :
    ∃ q : ℕ, 0 < q ∧ ∀ i, ‖w i ^ q - 1‖ < η
theorem exists_height_near_one (N : ℕ) {T η : ℝ} (hT : 0 < T) (hη : 0 < η) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ n : ℕ, 0 < n → n ≤ N → ‖(n : ℂ) ^ (-(I * τ)) - 1‖ < η
theorem LSeries_almost_period {f : ℕ → ℂ} {σ : ℝ} (hf : LSeriesSummable f σ) {δ : ℝ}
    (hδ : 0 < δ) {T : ℝ} (hT : 0 < T) :
    ∃ τ : ℝ, T ≤ τ ∧ ∀ s : ℂ, σ ≤ s.re → ‖LSeries f (s + I * τ) - LSeries f s‖ ≤ δ
theorem LSeries_zeros_unbounded {f : ℕ → ℂ} {σ1 : ℝ}
    (hA : AnalyticOnNhd ℂ (LSeries f) {z : ℂ | σ1 < z.re})
    (hS : ∀ σ : ℝ, σ1 < σ → LSeriesSummable f σ)
    {z0 w : ℂ} (hz0 : σ1 < z0.re) (h0 : LSeries f z0 = 0) (hw : σ1 < w.re)
    (hw0 : LSeries f w ≠ 0) {ε : ℝ} (hε : 0 < ε) (T : ℝ) :
    ∃ s : ℂ, |s.re - z0.re| < ε ∧ T < s.im ∧ LSeries f s = 0
```

## #print axioms (verbatim)

```
'FrustratedOptimality.M4.exists_pow_near_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.exists_height_near_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.norm_natCast_cpow_neg_I_mul_sub_one_le' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.LSeries_almost_period' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.LSeries_zeros_unbounded' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_unbounded' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_near_M3_unbounded' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_unbounded_fine' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.M4.leech_zeta_infinitely_many_zeros_beyond_abscissa_leechCoeff' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.M4.leech_LSeries_zeros_infinite' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## What this does not give

- F1.2 itself (`LeechZeros.leech_zeta_infinitely_many_zeros_beyond_abscissa`) is stated for `LeechZeros.a`
  (`sorry`); the theorem here has the same shape for `leechCoeff`. Same human gate as F1.1/M3.
- No density (≫ T zeros up to T), no bound on the heights (pigeonhole gives log10 τ up to ~10^14–10^17,
  `LEECH_M4_BUDGET.md`), no zeros near the other Proskurin zeros (M3′; the general theorem would give them from
  one certificate each).
- Lattice meaning of `leechCoeff` (M5) is not used.
- The module is not imported by `FrustratedOptimality.lean` (as for the other Leech modules); `LEECH_TOOLS.md` §2a
  and `ROADMAP_LEECH.md` status rows are not updated here.

## Verification requested

Independent verifier (another agent or Xav): fresh-clone rebuild of `LeechM4.lean` with `lc_leech.sh`,
`#print axioms`, own mutants, and reading `LSeries_almost_period` / `LSeries_zeros_unbounded` against Bohr /
Davenport–Heilbronn; then Xav's decision on the statement (leechCoeff vs `LeechZeros.a`).
