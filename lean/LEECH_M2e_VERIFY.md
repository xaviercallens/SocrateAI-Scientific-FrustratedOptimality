# LEECH_M2e_VERIFY — independent verification of `LeechZeta.lean` and `LeechHecke.lean` (M2e)

Verifier: a second Claude Code agent (not the producer), 16 Dec 2026. Target commit `343e96f`
(with `5b0cdec`).

**Verdict: accept_with_notes.** Status of every theorem stays **proposed tier A (awaiting review)**:
only Xav can promote (AGENTS.md rule 3).

## 1. Fresh-clone rebuild

Clone at `343e96f` in `/mnt/data/xdev-cache/leech-olean/verify3/clone`, `ROOT=<clone>/lean`,
`lean/lc_leech.sh` (no lake, one Lean process at a time, `taskset -c 2,3`, `nice -n 19`).
Log: `/mnt/data/xdev-cache/leech-olean/logs/v3_build.log`.

```
== LeechCoeff   rc=0 seconds=34
== LeechTau     rc=0 seconds=74
== LeechM2b     rc=0 seconds=94
== LeechZeta    rc=0 seconds=8
== LeechHecke   rc=0 seconds=17
== audit (verify3/Audit2.lean)   rc=0 seconds=577
```

No warnings. (The first audit run in that log ends with `rc=1`: a type error in the verifier's own
meta command, fixed in `Audit2.lean`. It is not an error of the files under review.)
`grep -E "sorry|native_decide|axiom|opaque|implemented_by|unsafe|set_option|extern"` on the five
Leech sources: 0 hits. `b1e9cc9..343e96f` touches only `LeechZeta.lean`, `LeechHecke.lean` and
`LEECH_M2e_LOG.md`; `LeechZeros.lean` is not touched.

## 2. Axioms (verbatim, log `logs/v3_audit2.log`)

Every constant of the modules `FrustratedOptimality.*` imported by the audit (auxiliary ones included):

```
constants=319 bad=[] axiomsUnion=[Quot.sound, Classical.choice, propext]
```

`#print axioms`:

```
'FrustratedOptimality.Leech.tau_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_eleven_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_pow_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.LSeries_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_smul_sub' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_eq_zeta_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_le_exp' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.pow_six_mul_exp_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le_of_mem_fd' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_petersson_discriminant' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_discriminant_mul_im_pow_six_le' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.norm_tau_le' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## 3. Statement meaning (audit with `pp.fullNames`)

- `leech_LSeries_eq_zeta_sub_tau : ∀ {s : ℂ}, 12 < s.re → LSeries leechCoeff s =
  65520 / 691 * (riemannZeta s * riemannZeta (s - 11) - LSeries tau s)`.
  `riemannZeta` and `LSeries` are Mathlib's root objects. `tau n` is the n-th coefficient of
  `qExpansion 1 ⇑CuspForm.discriminant` (Mathlib's Δ).
- `norm_tau_le : ∀ {n : ℕ}, 1 ≤ n → ‖tau n‖ ≤ 6 / 5 * ↑n ^ 6`. The constant is a numeral, so it is
  uniform in n.
- Non-vacuity, compiled in the audit: Σa(n)n⁻¹⁴ and Στ(n)n⁻¹⁴ are summable;
  ζ(14)ζ(3) − L(τ,14) ≠ 0 (from the identity and M2b); `tau 1 = 1`, `tau 2 = -24`;
  the bound with 9/10 in place of 6/5 is **false** (n = 1).
- Summability on the claimed region: τ for Re s > 7 (`tau_LSeriesSummable`, from Mathlib's
  non-explicit `qExpansion_isBigO`), σ₁₁ and n¹¹ for Re s > 12, ζ for Re s > 1 (Mathlib),
  a(n) for Re s > 12 (`leechCoeff_LSeriesSummable`, verified at M1).

## 4. Independent numeric check (`python3 -I`, script `verify3/num/check.py`)

- τ(n), n ≤ 2000, exact integers from q∏(1−qᵐ)²⁴ (pentagonal series, cross-checked against the
  direct product for the first 200 terms): max |τ(n)|/n⁶ = 1.0 at n = 1; for n ≥ 2 it is 0.375 (n = 2).
  All ≤ 6/5.
- a(n) recomputed from the σ-formula of `a3`: 691·a(n) = 65520(σ₁₁(n) − τ(n)) exactly, n ≤ 2000.
- Identity by partial sums (ζ by Euler–Maclaurin, floating point, so tier C as a check):

| s | N | \|LHS − RHS\| | size of the tail (integral estimate) |
|---|---|---|---|
| 14 | 500 / 1000 / 2000 | 1.89e-4 / 4.74e-5 / 1.18e-5 | 1.90e-4 / 4.74e-5 / 1.19e-5 |
| 14+5i | 500 / 1000 / 2000 | 7.03e-5 / 1.76e-5 / 4.40e-6 | (bounded by the line above) |
| 16+2i | 500 / 1000 / 2000 | 3.38e-10 / 2.12e-11 / 1.35e-12 | 3.79e-10 / 2.37e-11 / 1.48e-12 |

The difference is of the size of the truncation error of the left side and decays at the expected rate.

## 5. Mutants (`/mnt/data/xdev-cache/leech-olean/mutants3/`, log `logs/v3_mutants.log`)

| Mutant | Change | Result |
|---|---|---|
| A_zeta_shift | ζ(s−11) → ζ(s−10) in the main identity | rc=1, unsolved goal (line 99) |
| B_const | 65520 → 65521 in the main identity | rc=1, unsolved goal (line 99) |
| C_sigma_threshold | σ₁₁ summability claimed for Re s > 11 (false) | rc=1, type mismatch (lines 39, 100) |
| D_K_nine_tenths | 6/5 → 9/10 everywhere in LeechHecke (false at n = 1) | rc=1, `⊢ False` (line 163) |

4/4 fail. A failed mutant shows the statement is tied to the proof; it is not by itself a disproof.

## 6. Notes

1. **`lake build` does not check these files.** The root `FrustratedOptimality.lean` imports only
   `LeechZeros`, `D5D6Uniqueness`, `LadderE1`, and no Leech proof file. The tier A definition of
   AGENTS.md asks for a green `lake build`; what was done here is a direct `lean` build of each file.
   Before a promotion: add the imports to the root file and run `lake build`.
2. "Leech series" means the Dirichlet series of the explicit σ-formula a(n). That a(n) counts lattice
   vectors (M5) is not proved in Lean. The French summary of the producer does not say this.
3. The identity is proved for Re s > 12 only; nothing is said about the analytic continuation.
4. The bound is n⁶ (Hecke), not Deligne's n^{11/2}. 6/5 is not claimed optimal; on n ≤ 2000 the
   largest ratio is 1, at n = 1.
5. No certified zero yet: M3 still needs R1, R2, R3, as the producer says.
6. `ROADMAP_LEECH.md` is not updated, and the id `M1c` has no row there.
