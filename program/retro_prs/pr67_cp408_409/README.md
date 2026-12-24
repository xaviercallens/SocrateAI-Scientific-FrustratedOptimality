# Support · Lean audit of computations/formal CP-408 and CP-409 (kernel replay, axioms, non-vacuity of CP-409)

Contributed under CC BY 4.0. Status: **reproducibility support**, not new mathematics, not an independent mathematical review of the written CP-408/CP-409 arguments. Base: upstream `main` at `5804a027`; blobs of the six audited files, in the order listed below: `8c0222b0`, `96b1c3b4`, `7b2af5b2`, `01854427`, `f0b6b66a`, `de570062`. Nothing upstream is edited.

## What was checked
1. **Kernel replay of all six files**, unchanged: `cp408/ComplementaryQuarter.lean`, `DisjointSwapHalfSum.lean`, `RootedRecord.lean`, `SealedOperandGluing.lean`, `cp409/CubicCoveringArithmetic.lean`, `EndpointHeightBudget.lean`. The upstream files already end with `#print axioms` for 37 of their 38 public theorems; the missing one (`CP408.mem_available` in `SealedOperandGluing.lean`) was added in the compiled copy, and each file was compiled standalone. Result: every file gives **rc 0, no warning, no error**. Of the 38 declarations, 30 depend on `propext`, `Classical.choice` and `Quot.sound`, 3 on `propext` and `Quot.sound`, 4 on `propext` only, and one (`CP408Quarter.upper_singleton_seal`) on no axiom. A scan for the keywords `sorry`, `admit`, `native_decide`, `axiom`, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern` and `implemented_by` finds none (other than the `#print axioms` commands). Axiom lines, one per declaration, sorted within each file: [compile_output.txt](compile_output.txt).
2. **Non-vacuity of CP-409.** A theorem whose hypotheses cannot hold together proves nothing. [Witnesses409.lean](Witnesses409.lean) applies eight of the ten CP-409 theorems to explicit values in the same compilation unit, which shows their hypotheses are jointly satisfiable; the other two, `same_sign_gap` and `logarithmic_width`, are not applied directly (they are used inside the upstream proofs of `all_signs_cancel` and `endpoint_height_budget`):
   - `cube_root_two`: `∃ s : ℝ, 0 < s ∧ s^3 = 2`, so the recurring hypothesis is satisfiable (s = 2^(1/3)).
   - `cube_root_lower_rational` is applied with b = s.
   - `all_signs_cancel` is applied with u = v = (1, 1, 1); this needs 1 < s, which is proved from s³ = 2.
   - `coordinate_large` is applied with x = y = z = 1.
   - `strict_cancel_product` is applied with x = y = z = 0, using `cube_half_cancel`.
   - `sum_cubed_lt_480` is applied with (a, b, d) = (1, 1.259, 5).
   - `endpoint_height_budget` and `two_prime_log_budget` are applied with t = 1, p = 1, q = 9, K = 1, v = 1, h = 0, R = log 9 (and c = W = 1 for the first).
   - `endpoint_height_budget` is applied a second time with the primes p = 2 and q = 11: t = 1, K = c = W = 1, v = 15, h = (log 4500)/3, R = (2/3)(log 2 + log 11). Here R < h, so the factor t/(t+1) of the conclusion is needed. This witness was supplied by the second-family review.
   - `endpoint_height_budget` is applied a third time with t = 2, p = 2, q = 83, K = c = W = 1, v = 10, h = (log 2000)/3, R = log 166 (t > 1, primes, h > 0); also supplied by that review.
   All ten witnesses are named theorems and depend on standard axioms only.

## Reproduce
- Toolchain: Lean `v4.34.0-rc2` with Mathlib `85e3a25e` (and its pinned dependencies). There is no lakefile for `computations/formal`; each file is compiled standalone with `lean -DautoImplicit=false <file>`, with the Mathlib build directories on `LEAN_PATH`.
- `bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean`, then `lean -DautoImplicit=false W409.lean` (about 40 s on one core) gives rc 0 and the ten witness axiom lines. The script can be run from the repository root or from its own directory. It removes the `import` and `#print axioms` lines of the two upstream files and changes nothing else in them.

## Limits (stated, not hidden)
- The witnesses for the two budget theorems are small (t = 1 or 2; in the first two, h = 0 and p = 1, q = 9 are not primes); they show satisfiability, not that the regime of CP-409 (large t, the actual primes) is reached. Whether the hypotheses hold for the objects of the written CP-409 argument is not checked here.
- The CP-408 files were replayed (kernel and axioms) but not tested for vacuity. `halfSum_obstruction` concludes `False`, so its non-vacuity question is different: it is about whether the hypotheses model the intended configuration, and that is a mathematical question for review.
- Produced with AI assistance (Claude, Anthropic). A model of a second family (Gemini, Google) recompiled the six files and the witnesses with the same toolchain and wrote mutants; one of them (a contradictory hypothesis added to `cube_root_lower_rational`) passed the first version of the witnesses and is rejected by this one. No human has replayed this. The submitter has read every file before opening the PR.
