# ArgBound — Lean tool for zero-free half-planes of combinations of Euler products
Design note (Drive, 18 Dec 2026, "Outil Lean — zéros des combinaisons de produits eulériens"): five modules.
Order and stop criteria: T1 OnePrime; T2 LocalFactor + Criterion + internal ζ test; T3 PrimeTail (stop if too loose
for σ < 1.5); T4 Certificate + q = 5 example (stop on disagreement with F18b); T5 conditional Niemeier example +
negative controls (stop if a negative control succeeds). A Mathlib contribution only after T3, after a Zulip
discussion, and only on Xav's decision. No contact before that. AI assistance is declared.
Mathlib already has general Euler products (`EulerProduct.eulerProduct_hasProd`) and L-series; no per-prime argument
bounds, zero-free half-planes for combinations, or explicit prime-tail bounds were found by the design note: to be
confirmed by a Mathlib/Zulip search before any novelty statement.

Status
- **T1 `OnePrime.lean`: compiled** (rc 0, 17 s, Lean v4.34.0-rc2, Mathlib 85e3a25e00; `OnePrime_compile_output.txt`).
  `abs_im_log_one_sub_le_arcsin`: |Im Log(1 − x z)| ≤ arcsin x for 0 ≤ x < 1, ‖z‖ = 1; standard axioms only. No tier
  claimed: producer = the author of this file, verification requested.
- A second draft with the same statement, `OnePrimeArgBound.lean` (pasted from another session, marked "NOT COMPILED"),
  was compiled as is: it fails (4 errors: `abs_le_of_sq_le_sq'` used as an equivalence, a `Function expected`, two
  invalid projections). It is not kept; `OnePrime.lean` replaces it. Its idea (square both sides, (Re z − x)² ≥ 0)
  is the one used here.
- **T2 `Criterion.lean`: compiled** (rc 0, 13 s; `Criterion_compile_output.txt`; needs `ArgBound.OnePrime` and `ArgCriterion` built as modules:
  `lean/lc_leech.sh lean/ArgBound/OnePrime.lean ArgBound.OnePrime`, then `ROOT=<repo>/experiments/F18_beyond_lattices/lean
  lean/lc_leech.sh experiments/F18_beyond_lattices/lean/ArgCriterion.lean ArgCriterion`). Three theorems, standard axioms only:
  `abs_im_log_one_sub_le_arcsin_norm` (|Im Log(1 - u)| <= arcsin ‖u‖ for ‖u‖ < 1), `abs_im_sum_log_le` (a local factor of
  degree d: <= d arcsin x), `ne_zero_of_euler_ratio` (the assembly: F = c(1 + exp Λ), Σ(arcsin‖a_i‖ + arcsin‖b_i‖) < π ⇒ F ≠ 0).
  The identification of an actual Dirichlet series with c(1 + exp Λ) is not in Lean yet.
- **T3a `TailInt.lean`: compiled** (rc 0, 13 s). `tsum_tail_rpow_le`: Σ_{n>N} n^(-σ) ≤ N^(1-σ)/(σ-1) over the integers, by Mathlib's
  series-integral comparison. Too loose near σ = 1 as a bound for primes (N = 10^5, σ = 1.13: ≈ 1.4 against ≈ 0.3); fine for σ ≥ 2.
  The prime version (Chebyshev + Abel summation) is not done, and it is the one the F18/F21 numbers need.
- **`Q5.lean`: compiled** (rc 0, 25 s, re-run by me; 365 lines, no sorry/axiom, standard axioms). `ArgBound.q5_ne_zero`: for Re s > 1 and the
  arcsin inequality hA as a HYPOTHESIS, (1/2)(1+3·5^-s)ζ(s) + (1/2)L(s,χ5) ≠ 0. Real Euler products from Mathlib (ζ, L(χ5)), local identity
  checked by cases mod 5. The numerical hA itself (Σ over inert primes) is not proved in Lean: it is the Arb part (F18c/e). Producer: subagent (Sonnet); verification owed.
- Not started: the prime tail T3, T4 (certificate format), T5 (examples and negative controls). The logical core of the criteria is already in
  `experiments/F18_beyond_lattices/lean/ArgCriterion.lean`.
