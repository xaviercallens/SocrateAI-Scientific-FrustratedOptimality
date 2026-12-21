# Support · Lean audit of computations/formal CP-408 and CP-409 (kernel replay, axioms, non-vacuity of CP-409)

Contributed under CC BY 4.0. Status: **reproducibility support**, not new mathematics, not an independent mathematical review of the written CP-408/CP-409 arguments. Base: upstream `main` at `5804a02`. Nothing upstream is edited.

## What was checked
1. **Kernel replay of all six files**, unchanged: `cp408/ComplementaryQuarter.lean`, `DisjointSwapHalfSum.lean`, `RootedRecord.lean`, `SealedOperandGluing.lean`, `cp409/CubicCoveringArithmetic.lean`, `EndpointHeightBudget.lean`. Each was compiled standalone, with a `#print axioms` line appended for every public `theorem`/`lemma` (38 declarations). Result: every file gives **rc 0, no warning, no error**. Every declaration depends only on `propext`, `Classical.choice` and `Quot.sound`; two declarations of `ComplementaryQuarter` depend on no axiom. A scan for `sorry`, `admit`, `native_decide`, `axiom`, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern` and `implemented_by` finds none. Raw lines: [compile_output.txt](compile_output.txt).
2. **Non-vacuity of CP-409.** A theorem whose hypotheses cannot hold together proves nothing. [Witnesses409.lean](Witnesses409.lean) applies the main CP-409 theorems to explicit values in the same compilation unit, which shows their hypotheses are jointly satisfiable:
   - `cube_root_two`: `∃ s : ℝ, 0 < s ∧ s^3 = 2`, so the recurring hypothesis is satisfiable (s = 2^(1/3)).
   - `all_signs_cancel` is applied with u = v = (1, 1, 1); this needs 1 < s, which is proved from s³ = 2.
   - `coordinate_large` is applied with x = y = z = 1.
   - `strict_cancel_product` is applied with x = y = z = 0, using `cube_half_cancel`.
   - `sum_cubed_lt_480` is applied with (a, b, d) = (1, 1.259, 5).
   - `endpoint_height_budget` and `two_prime_log_budget` are applied with t = 1, p = 1, q = 9, K = 1, v = 1, h = 0, R = log 9 (and c = W = 1 for the first).
   The four named witnesses also depend on standard axioms only.

## Reproduce
- Toolchain: Lean `v4.34.0-rc2` with Mathlib `85e3a25e` (and its pinned dependencies). There is no lakefile for `computations/formal`; each file is compiled standalone with `lean -DautoImplicit=false <file>`, with the Mathlib build directories on `LEAN_PATH`.
- `bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean`, then `lean -DautoImplicit=false W409.lean` (about 35 s on one core) gives rc 0 and the four witness axiom lines.

## Limits (stated, not hidden)
- The witnesses for the two budget theorems are deliberately small (t = 1, h = 0); they show satisfiability, not that the regime of CP-409 (large t, the actual primes) is reached. Whether the hypotheses hold for the objects of the written CP-409 argument is not checked here.
- The CP-408 files were replayed (kernel and axioms) but not tested for vacuity. `halfSum_obstruction` concludes `False`, so its non-vacuity question is different: it is about whether the hypotheses model the intended configuration, and that is a mathematical question for review.
- Producer and checker are the same AI model family (Claude, Anthropic); no second family or human has replayed this yet. AI assistance is declared; the submitter has read every file before opening the PR.
