# Lean 4 formalisation of the harmony / frustration decomposition (article 2)

Written 25 December 2026 with AI assistance (Claude Code). Tier proposed by the producer: none; a tier A needs a human reading
of `Statements.lean` (protocol 6 bis of the brief). Not checked by a second model family.

| File | Role |
|---|---|
| `Statements.lean` | the nine statements, written with Mathlib notions only |
| `Main.lean` | the proofs |
| `Challenge.lean` | the same statements with `sorry`, imported by nothing |
| `scripts/PrintAxioms.lean`, `audit.log` | `#print axioms` of each theorem: `propext`, `Classical.choice`, `Quot.sound` only |
| `scripts/PrintStatements.lean`, `statements_elaborated.txt` | each statement printed with `pp.all` |

What is proved (for any finite set of classes with positive weights `w`, standing for 1/|O|):
1. `selfAdjoint`: mass symmetry `w x N x y = w y N y x` makes the operator self-adjoint for the mass-weighted product.
2. `constantEigen`, `complementStable`: with constant row sums, the constant function is an eigenvector and its orthogonal
   complement is stable.
3. `harmonyEqMassShare`: the squared cosine between the indicator of a class and the constant function is `w x / ∑ w`.
   **The "harmony" of the brief is the Minkowski–Siegel weight.**
4. `frustrationPythagoras`, `massSharesSumToOne`: the remainder is orthogonal to the constant function, its squared norm is
   `w x (1 - μ)`, and the weights μ add up to one.
5. `rank16`: the rank-16 matrix (14670, 18225; 12870, 20025), its mass symmetry 286 x 18225 = 405 x 12870, eigenvalues
   32895 and 1800, eigenvector (405, -286), characteristic polynomial, and the mass shares 286/691 and 405/691.
6. `rank24Masses` (added after the computation of `../dim24/`): for the 24 pairs (group order, Coxeter number), the sum of the
   inverse orders is the mass, and the mass-weighted mean of the Coxeter number is 2730/691.
7. `rank24GenusOne`: the arithmetic of the genus-one theta series of a rank-24 lattice with 24h roots: 196560 - 576h vectors
   of norm 4; the cusp coefficient 24h - 65520/691 never vanishes; among the Niemeier Coxeter numbers it is smallest at h = 4.

What is NOT formalised: lattices, neighbours, automorphism groups, theta series, modular forms. That the abstract statements
apply to the Kneser operator on a genus (mass symmetry, constant number of neighbours) is literature (`../LITTERATURE.md`,
section A). That the integers of `rank16` are the true neighbour counts is the exact computation of `../dim16/`.
Non-vacuity: the hypotheses of items 1 to 4 are satisfied by the rank-16 data of item 5.

Limits noted by the cross-family verifier (`../verify_agy/REPORT.md`; six mutants of the statements all fail, as they should):
`constantEigen` is a one-line rewrite; `rank16` is not instantiated inside Lean as an example of items 1 to 4 (the link is
prose); `rank24Masses` compares the sum with the mass written as a literal fraction, not with a formalised Bernoulli
product; in `rank24GenusOne` the non-vanishing is for integer h and the minimum is of the absolute value.

Scope sentence required by the brief: a successful check shows that the formal statement follows from the axioms according
to the kernel used; it does not say that the statement expresses what was intended.

Not done: `lake comparator`, a second kernel, a clean rebuild of Mathlib from source (prebuilt objects of the commit pinned
in `../../../lean/lake-manifest.json` were used through `LEAN_PATH`). Lean version and Mathlib commit: `audit.log`.
