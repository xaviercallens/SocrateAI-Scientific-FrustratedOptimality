# RESULT_STEP3 — the 24 x 24 matrix of 2-neighbours of the Niemeier lattices (25 December 2026)

Producer: Claude Code (written with AI assistance). Protocol: `../PREREG_STEP3.md`, committed before any neighbour count.
Exact integers throughout. **This is a reproduction**: the matrix, its eigenvalues and the graph are published (Nebe–Venkov,
Chenevier–Lannes, Borcherds). Proposed by the producer: tier B for the matrix as a reproduction; none set. Not yet seen by a
verifier of another model family.

## Computation
- 23 rows enumerated in 9 minutes (budget: 6 hours): for each lattice, the 8 390 655 isotropic classes of L/2L are grouped
  into 5 to 75 orbits of a subgroup of O(L) (`orbits/`, Rust), and one exact neighbour is built per orbit (`step3.py`, PARI).
- The Leech row is not enumerated: it is filled by the mass symmetry (98 280 neighbours isometric to Leech, 8 292 375
  isometric to 24 A1).
- Matrix, distances and verdicts: `out/RESULT_STEP3.json`; full text: `out/step3_analysis.txt`.

## Controls: all pass
- S1: each of the 23 enumerated rows adds up to 8 390 655, and the orbit program finds that number of isotropic classes.
  **Deviation**: the preregistration said the Leech row sum would be "a real test"; it is not, because the diagonal entry
  of that row cannot be obtained by symmetry and was fixed by the row sum. The Leech row is tested by S3 and S5 instead.
- S2: mass symmetry holds for all pairs of enumerated rows.
- **S3: the characteristic polynomial splits into 24 distinct integer roots, and they are exactly the 24 values of
  Chenevier–Lannes, Table V.1** (8 390 655, 4 192 830, 2 098 332, ..., -48 528, -98 280).
- S4: the constant vector and the vector h - 2730/691 are eigenvectors for the first two eigenvalues.
- S5: Leech is adjacent to 24 A1 only; the diameter of the graph is 5.
- S6 (negative): swapping two rows changes the spectrum.

## Verdicts on the owner's predictions (criteria as frozen)
| Prediction | Result | Verdict | Producer's estimate before computing |
|---|---|---|---|
| D1: the distance to 8 A3 is monotone in the frustration F = 1 - mu | 3 violating pairs, all caused by 4 D6 (distance 1, lighter than 3 A8 and 2 A9 + D6 at distance 2) | **refuted**, narrowly | refuted, probability about 0.6 |
| D2: Spearman correlation between the distance to Leech and h at least 0.8 | 0.850 | **held** (nothing new: expected from Theorem B of Chenevier–Lannes) | held, about 0.9 |
| D3: the depth ranking of article 1 is monotone in the distance to Leech | 62 violating pairs; 8 A3 is at distance 2 from Leech and is the shallowest of all | **refuted** | refuted |
Not run, as announced: R1, and the control with T_3.

Distances (to 8 A3, to Leech): 24 A1 (1, 1); 12 A2 (1, 2); 8 A3 (0, 2); 6 D4 (1, 2); 6 A4, 4 A5 + D4, 4 A6, 2 A7 + 2 D5, 4 D6 (1, 3);
3 D8 (2, 3); Leech (2, 0); the others (2 or 3, 4 or 5). Farthest from Leech (distance 5): A17 + E7, A24, D24.

## Reading
- With the 24 eigenvalues reproduced exactly, the tool chain of `dim24/` (Gram matrices, orders, neighbours) is checked end
  to end against the literature.
- The graph distance to Leech follows the Coxeter number roughly (D2), but the depth of zeros does not follow the distance
  (D3): the depth is governed by |h - h*| (how large the Delta term is), not by how far the lattice is from Leech. This is
  the same conclusion as section 2 of `../NOTE_PLUS_LOIN.md`: one coordinate, and it is not a graph distance.

## What this does not show
Anything new about the matrix; anything about T_3 or other primes; anything about the 22 directions invisible to the Epstein
zeta function (their eigenvectors are in the matrix, but no invariant was tested against them).

## Verification requested
An independent recomputation of a few rows (for instance D24, 3 E8, 24 A1) and of the spectrum by another model family.
