# LEECH_F1_VERIFY — independent verification of commit 18f21eb (F1 frozen statements)

Verifier: independent agent (wrote none of the checked code). Date: 2026-12-17.
Commit checked: `18f21eb` — `lean/FrustratedOptimality/LeechZeros.lean` only.

**Verdict: accept_with_notes.** No defect found in the proofs. The notes below are bookkeeping only.
No tier is promoted here.

## 1. Statements unchanged
- The three theorem headers (`a_small`, `leech_zeta_has_zero_beyond_abscissa`,
  `leech_zeta_infinitely_many_zeros_beyond_abscissa`) were extracted from `b42d3bf` and `18f21eb`
  and compared with `diff`: byte-identical (names, binders, types, literals 12.37 / 12.40 / 23.31 /
  23.35 / 12.36, `LSeries a s = 0`). Namespace `FrustratedOptimality.Leech` unchanged.
- The elaborated types from `#check` match the source text.
- The only change of meaning is the body of `a`: `sorry` became `leechCoeff n`.
  `#print a` gives `fun n => leechCoeff n`.
- Other changes, none of which changes meaning:
  - `import Mathlib` was replaced by `import LeechZero1` and `import LeechM4`. LeechM4 itself imports
    Mathlib.
  - A helper lemma `a_eq_leechCoeff` was added (`funext fun _ => rfl`).
  - Three `#print axioms` lines were added.
  - The header comment and the docstring of `a` were rewritten.

## 2. Fresh build (separate oleans)
- Clone: `/mnt/data/xdev-cache/leech-olean/verifyF1/clone` at `18f21eb8aa9a…`.
- Oleans: `/mnt/data/xdev-cache/leech-olean/verifyF1/olean`. Script: `verifyF1/run.sh`. Lean
  v4.34.0-rc2. Built with plain `lean -o/-i`, one process at a time, `ulimit -v 40000000`. Run
  06:22–06:29, so cores 1-6 (before 07:00).
- Build order: LeechCoeff, LeechTau, LeechZeta, LeechHecke, LeechZeroExist, LeechEM, LeechEncl,
  LeechZero1, LeechM2b, LeechM2d, LeechM4, LeechZeros. LeechM2b had to be added because LeechM2d
  imports it.
- Result: every module rc=0 with 0 warnings. LeechZeros took 13 s.
- Logs: `verifyF1/run.log`, `verifyF1/logs/build_*.log`. Checksums of the new oleans:
  `verifyF1/logs/sha256_new.txt`.

## 3. leanchecker
`leanchecker -v FrustratedOptimality.LeechZeros` returned rc=0 in 15 s. Log: `verifyF1/logs/lc_LeechZeros.log`.

## 4. Axioms and forbidden keywords
- Audit file: `verifyF1/AuditF1.lean`. Log: `verifyF1/logs/audit.log`. All three theorems depend only
  on `[propext, Classical.choice, Quot.sound]`. There is no `sorryAx`.
- A grep of LeechZeros.lean for sorry, admit, native_decide, axiom, opaque, unsafe and
  implemented_by finds only:
  - the word `sorry` inside the header comment (line 8);
  - the `#print axioms` commands.

## 5. Mutants (copies in `verifyF1/mut`, script `verifyF1/mut.sh`)
| mutant | change | result |
|---|---|---|
| mA | F1.1: `12.386 < s.re` | FAIL (rc=1, `linarith failed`) |
| mB | F1.2: `12.39 < s.re` | FAIL (rc=1, `linarith failed`) |
| mC | `a 2 = 196561` | FAIL (rc=1, type mismatch with `leechCoeff_small`) |
| mD | `a n := leechCoeff (n+1)` | FAIL (rc=1, `rfl` type mismatch in `a_eq_leechCoeff`) |
| ctrl | unmodified copy | PASS (rc=0, same axioms) |

In mD, only `a_eq_leechCoeff` reports an error. The later proofs elaborate against that broken
lemma, but the file as a whole is rejected.

## Notes
1. **Root build cost.** `lean/FrustratedOptimality.lean` imports `LeechZeros`. A `lake build` of the
   root therefore now pulls in all the Leech modules (about 7 min, about 7 GB). Lake was not run
   here because the root filesystem is full.
2. **Wrong threshold in a docstring (older than this commit, kept unchanged).** The F1.2 docstring
   says "Re s > 12.37", but the frozen statement says `12.36 < s.re`. The statement is the binding
   text. The proof gives about Re s > 12.383 (M4 with δ = 1/1000).
3. **Decision recorded after the code.** The header says Xav's decision is recorded in `LL.md`. It
   is recorded in LL-14, commit `40064c0`, which comes after `18f21eb`. It is consistent now.
