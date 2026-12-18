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
- Not started: T2 to T5. The logical core of the criteria is already in
  `experiments/F18_beyond_lattices/lean/ArgCriterion.lean`.
