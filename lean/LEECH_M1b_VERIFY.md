# LEECH_M1b_VERIFY — independent verification of M1b (`LeechTau.lean`) and M2b (`LeechM2b.lean`)

Verifier: a second Claude Code agent (not the producer), 16 Dec 2026. Target commit `aa4f9cc`
(with `dbc4fb5` M1b and `52d394c` ROOT override).

**Verdict: accept_with_notes.** Status of every theorem stays **proposed tier A (awaiting review)**:
only Xav can promote (AGENTS.md rule 3).

## 1. Fresh-clone rebuild

Clone of the repo at `aa4f9cc` in `/mnt/data/xdev-cache/leech-olean/verify2/clone`, `ROOT=<clone>/lean`,
`lean/lc_leech.sh` (no lake, one Lean process at a time, `taskset -c 2,3`, `nice -n 19`).
Log: `/mnt/data/xdev-cache/leech-olean/logs/v2_build.log`.

```
== LeechCoeff   rc=0 seconds=17
== LeechTau     rc=0 seconds=42
== LeechM2b     rc=0 seconds=54
== audit        rc=0 seconds=6
```

No warnings. `grep -nE "sorry|native_decide|axiom|opaque|implemented_by|unsafe|set_option|extern|ofReduceBool"`
on `LeechCoeff.lean`, `LeechTau.lean`, `LeechM2b.lean`: no hit. `LeechCoeff.lean` and `LeechZeros.lean`
unchanged since the M1/M2a verification (`git diff a3b9cce aa4f9cc` empty on both).

## 2. `#print axioms` (verbatim, audit file `/mnt/data/xdev-cache/leech-olean/AuditV2.lean`)

```
'FrustratedOptimality.Leech.bernoulli_twelve' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₆_sq_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_isCuspForm' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.E₁₂SubE₆SqForm_qExpansion_eq_smul' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'FrustratedOptimality.Leech.tau_formula' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_sigma_sub_tau' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.tau_three' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_eleven_to_forty' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.rr_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sqrt_le_rr' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw2_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw2_finite' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw2_tail_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sq_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw2_partial' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_term_le_bw2' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_ne_zero_of_twentyseven_halves_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

No `sorryAx`, no `Lean.ofReduceBool`. Identical to the producer's log.

## 3. Statement meaning

Elaborated (`#print` / `#check` in the audit):

```
def FrustratedOptimality.Leech.tau : ℕ → ℂ :=
fun n => (PowerSeries.coeff n) (UpperHalfPlane.qExpansion 1 ⇑CuspForm.discriminant)
def CuspForm.discriminant : CuspForm (Matrix.SpecialLinearGroup.mapGL ℝ).range 12 :=
{ toFun := ModularForm.discriminant, ... }
ModularForm.discriminant_eq_q_prod : ∀ (z : UpperHalfPlane),
  ModularForm.discriminant z = Function.Periodic.qParam 1 ↑z * ∏' (n : ℕ), (1 - ModularForm.eta_q n ↑z) ^ 24
@leechCoeff_eq_sigma_sub_tau : ∀ {n : ℕ}, 0 < n → 691 * leechCoeff n = 65520 * (↑((ArithmeticFunction.sigma 11) n) - tau n)
@leech_LSeries_ne_zero_of_twentyseven_halves_le_re : ∀ {s : ℂ}, 27 / 2 ≤ s.re → LSeries leechCoeff s ≠ 0
```

- `tau` is Mathlib's `CuspForm.discriminant` (Δ = η²⁴, product formula `discriminant_eq_q_prod` in Mathlib), not
  a local object. The identity is not trivial by definition: it goes through dim S₁₂ = 1
  (`CuspForm.exists_smul_discriminant_of_weight_eq_twelve`) and the coefficient of q of E₁₂ − E₆².
  `tau_one` comes from Mathlib's `discriminant_qExpansion_coeff_one`, so τ is not the zero sequence.
- Normalisation: a(n) = (65520/691)(σ₁₁(n) − τ(n)), the classical Θ_Λ = E₁₂ − (65520/691)Δ, matches roadmap row M1b.
- M2b: `leechCoeff_LSeriesSummable` (Re s > 12, LeechCoeff.lean, verified at M1) is used in the proof and
  covers 27/2 ≤ Re s, so `LSeries` is the true sum there, not a junk value.

## 4. Independent arithmetic check (`python3 -I lean/LEECH_M1b_verify_check.py`, exact `Fraction`/int)

- τ(n) computed from q∏(1−qᵐ)²⁴ (independent of Mathlib): τ(1..3) = 1, −24, 252; 691·a(n) = 65520(σ₁₁(n) − τ(n))
  for all n ≤ 30; also a(n) = coeff of E₄³ − 720Δ for n ≤ 30 (third route). True.
- M2b constants redone (the producer's script was not archived; this one is): every `rtNum n` (n = 3..41) is exactly
  ⌈10⁵√(2/n)⌉ (checked by integer squares); `a3` table 11..40 matches; finite part Σ_{n=3..40} = 178037.4128 ≤ 178038;
  tail 259·2¹³·0.22087/40 = 11715.6516; total 189753.6516 < 196560; margin 6806.35 (3.5 %).
  These are also kernel-checked in Lean (`bw2_finite` by `norm_num`, `sqrt_le_rr` by `interval_cases`), so the script is a
  cross-check, not a dependency. (Float context: the true Σ_{n≥3} a(n)(2/n)^{13.5} ≈ 180786.)

## 5. Mutants (`/mnt/data/xdev-cache/leech-olean/mutants2/`, outside the repo; log `logs/v2_mutants.log`)

| Mutant | Change | Result |
|---|---|---|
| A | `65520` → `65521` in `leechCoeff_eq_sigma_sub_tau` | rc=1, `ring failed` line 142 |
| B | `tau 2 = -24` → `-23` | rc=1, `ring failed` line 154 |
| C | `27 / 2 ≤ s.re` → `13 ≤ s.re` in the main M2b theorem | rc=1, type mismatch line 246 |
| D | `rtNum 40 = 22361` → `22360` (below √(2/40)·10⁵) | rc=1, unsolved goals in `sqrt_le_rr` line 102 |

4/4 fail where expected.

## Notes

1. `LeechTau`/`LeechM2b` (like `LeechCoeff`) are not imported by the root `FrustratedOptimality.lean`, so `lake build`
   does not build them; AGENTS.md tier A says "`lake build` vert". Verified here with the raw-`lean` recipe only.
2. τ ↔ q∏(1−qⁿ)²⁴ rests on Mathlib (`discriminant_eq_q_prod`), checked numerically here, not re-proved in Lean.
3. M2b deviates from roadmap row (N = 40, cruder tail, margin 3.5 % instead of 0.6 %); this is a proof-method change
   only, the statement is the roadmap's. The roadmap row could be updated.
4. The names `E₁₂`, `conv5`, `tau` live in `FrustratedOptimality.Leech`; `E₁₂` is an `abbrev` for Mathlib's `E (3 ≤ 12)`.
   Possible future clash if Mathlib adds `ModularForm.E₁₂` (both namespaces are opened). Cosmetic.
5. M5 (lattice meaning of a(n)) is still open; all statements are about the σ-formula Dirichlet series.

No overclaim found in the producer's log or commit messages.
