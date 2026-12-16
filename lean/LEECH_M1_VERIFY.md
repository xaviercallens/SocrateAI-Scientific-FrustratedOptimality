# LEECH_M1_VERIFY — independent verification of M0 + M1 + M2a (commits 5879e50, 7fe503f)

Verifier: a second Claude Code agent (not the producer), 16 Dec 2026. Verified commit: `7fe503f`.
**Verdict: accept_with_notes.** Status remains **proposed tier A (awaiting review)**. Only Xav can promote it (AGENTS.md rule 3).

## 1. Rebuild from source (fresh clone)

- `git clone` of the repo into `/mnt/data/xdev-cache/leech-olean/verify/clone` (HEAD `7fe503f`). The sha256 of
  `LeechCoeff.lean` matches the working tree: `f320b691…422a`.
- `lean/lc_leech.sh` hard-codes `--root=<repo>/lean`, so it rejects a file in the clone ("must be contained in root
  directory"). I used a copy, `verify/lc_v.sh`, that differs only in `--root` (diff: 1 line). Toolchain, Mathlib pin,
  `nice -n 19` and `taskset -c 2,3` are unchanged. I ran one Lean process at a time.
- `LeechCoeff.lean` imports only Mathlib modules, so no repo olean from earlier is used. The module olean was
  rewritten: mtime 10:09:07 before the build, 10:10:27 after.
- Build: `rc=0 seconds=16`, no warnings, no errors (`/mnt/data/xdev-cache/leech-olean/logs/verify_build.log`).
- `grep` of the file for `sorry|native_decide|axiom|opaque|implemented_by|extern|unsafe|set_option|macro|elab|@[` found
  nothing.
- The producer's commits change only `LeechCoeff.lean`, `LEECH_M1_LOG.md` and `lc_leech.sh`. `LeechZeros.lean` is
  untouched.

## 2. `#print axioms` (verbatim, `logs/verify_axioms.log`, 20 theorems; `bw_nonneg` added to the producer's list)

```
'FrustratedOptimality.Leech.a3_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_small' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_four_to_ten' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_five_le_sigma_eleven' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_eq_ofReal' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_im' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_re_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.sigma_le_two_mul_pow' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.conv_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.a3_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_leechCoeff_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leechCoeff_LSeriesSummable' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_finite' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_tail_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.cube_tail' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.bw_partial' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.norm_term_le_bw' depends on axioms: [propext, Classical.choice, Quot.sound]
'FrustratedOptimality.Leech.leech_LSeries_ne_zero_of_fourteen_le_re' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
```

No `Lean.ofReduceBool` (so no `native_decide`) and no `sorryAx`.

## 3. Statements (elaborated, from the same audit run)

```
def a3 : ℕ → ℕ := fun n => 260 * (σ 11 n - σ 5 n) + 65520 * ∑ k ∈ Finset.Ioo 0 n, σ 5 k * σ 5 (n - k)
def leechCoeff : ℕ → ℂ := fun n => ↑(a3 n) / 3
@leech_LSeries_ne_zero_of_fourteen_le_re : ∀ {s : ℂ}, 14 ≤ s.re → LSeries leechCoeff s ≠ 0
@leechCoeff_LSeriesSummable : ∀ {s : ℂ}, 12 < s.re → LSeriesSummable leechCoeff s
norm_leechCoeff_le : ∀ (n : ℕ), ‖leechCoeff n‖ ≤ 259 * ↑n ^ 11
leechCoeff_small : leechCoeff 1 = 0 ∧ leechCoeff 2 = 196560 ∧ leechCoeff 3 = 16773120
```

- These are the statements of ROADMAP §3 row M1 and §4 items 2–4, word for word up to names.
- **Junk value.** Summability is proved for Re s > 12, which contains the M2a region Re s ≥ 14, and the M2a proof
  uses it (`hsum.tsum_eq_add_tsum_ite 2`). Also, a junk `tsum` would equal 0, so a junk value could never make a
  `≠ 0` statement true. The statement is not vacuous.
- The truncated ℕ subtraction in `a3` is harmless, because `sigma_five_le_sigma_eleven` is proved.

## 4. Independent check of the coefficients (`python3 -I`, Fractions; `verify/py/check.py`)

I took τ from q∏(1−qⁿ)²⁴ and computed θ = E₁₂ − (65520/691)Δ, with E₁₂ coefficient (65520/691)σ₁₁. For n ≤ 40 it
equals `a3 n / 3` exactly. a(1..4) = 0, 196560, 16773120, 398034000. a3(1..10) agrees with `a3_small` and
`a3_four_to_ten`. The finite part Σ_{n=3..10} a(n)(2/n)¹⁴ is 112623.179 ≤ 112624. The tail bound is
259·2¹⁴/110 = 38576.87. The total is 151200.87 < 196560. max a(n)/n¹¹ for n ≤ 40 is 95.977 (at n = 2), so 259 is a
valid constant.

## 5. Mutation test (`/mnt/data/xdev-cache/leech-olean/mutants/`, outside the repo; logs `logs/mutant_*.log`)

| Mutant | Change | Result |
|---|---|---|
| M1_a3two | `a3 2 = 589681` | rc=1 (`decide` proved the proposition false) |
| M2_bound95 | `‖leechCoeff n‖ ≤ 95 * n^11` (false at n = 2) | rc=1 (`linarith failed`) |
| M3_thirteen | M2a hypothesis `13 ≤ s.re` | rc=1 (type mismatch: `norm_term_le_bw` needs 14) |
| M4_finite | `bw_finite … ≤ 112623` (true value 112623.18) | rc=1 (unsolved goals) |

All four mutants fail to compile. M3 is probably a *true* statement (F2 gives Re s ≥ 13.412, and F8 puts the zeros
below 12.93), so its failure shows only that the proof is tied to σ ≥ 14.

## 6. Notes and small overclaims

1. Arithmetic slip in the log. 112624 + 259·2¹⁴/110 = 151200.87, not "≈ 151201.2". The margin of about 45359 is
   still correct. This has no effect on Lean.
2. `lc_leech.sh` hard-codes `--root`, so it cannot run from a fresh clone as is. Future verifiers need a one-line
   root override, for example a `ROOT=${ROOT:-…}` variable. This is not a correctness issue.
3. The scope is as the producer states. Everything is about Σ a(n) n^{-s} with a(n) given by the σ-formula. The
   identification with (65520/691)(σ₁₁ − τ) (M1b) and with the Leech lattice (M5) is open in Lean. My check of that
   identity (§4) is numerical, n ≤ 40, tier B at most, not a proof.
4. Deviations from the roadmap, both harmless: `nice -n 19`, and a 1/110 tail instead of 1/220.
5. The human gate on `LeechZeros.a` is untouched and still open.

result: accept_with_notes. M0 + M1 + M2a stay **proposed tier A (awaiting review)**, to be promoted only by Xav.
