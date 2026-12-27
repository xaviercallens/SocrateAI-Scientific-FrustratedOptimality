# RESULT_STEP3 — the 24 x 24 matrix of 2-neighbours of the Niemeier lattices (25 December 2026)

Producer: Claude Code (written with AI assistance). Protocol: `../PREREG_STEP3.md`, committed before any neighbour count.
Exact integers throughout. **This is a reproduction**: the matrix, its eigenvalues and the graph are published (Nebe–Venkov,
Chenevier–Lannes, Borcherds). Proposed by the producer: tier B for the matrix as a reproduction; none set. Verified by another model family on 25 December (see the last section).

## Computation
- 23 rows enumerated in 9 minutes (budget: 6 hours): for each lattice, the 8 390 655 isotropic classes of L/2L are grouped
  into 5 to 75 orbits of a subgroup of O(L) (`orbits/`, Rust), and one exact neighbour is built per orbit (`step3.py`, PARI).
- The Leech row is not enumerated: its off-diagonal entries are filled by the mass symmetry (8 292 375 neighbours isometric to
  24 A1, none elsewhere) and its diagonal entry (98 280 isometric to Leech) by the row sum.
- Matrix, distances and verdicts: `out/RESULT_STEP3.json`; full text: `out/step3_analysis.txt`.

## Controls: all pass
- S1: each of the 23 enumerated rows adds up to 8 390 655, and the orbit program finds that number of isotropic classes.
  **Deviation**: the preregistration said the Leech row sum would be "a real test"; it is not, because the diagonal entry
  of that row cannot be obtained by symmetry and was fixed by the row sum. The off-diagonal part of the Leech row is tested by S5, its diagonal entry by S3 and S4.
- S2: mass symmetry holds for all pairs of enumerated rows.
- **S3: the characteristic polynomial splits into 24 distinct integer roots, and they are exactly the 24 values of
  Chenevier–Lannes, Table V.1** (8 390 655, 4 192 830, 2 098 332, ..., -48 528, -98 280).
- S4: the constant vector and the vector h - 2730/691 are eigenvectors for the first two eigenvalues.
- S5: Leech is adjacent to 24 A1 only; the diameter of the graph is 5.
- S6 (negative): swapping two rows changes the spectrum.

## Verdicts on the owner's predictions (criteria as frozen)
| Prediction | Result | Verdict | Producer's estimate before computing |
|---|---|---|---|
| D1: the distance to 8 A3 is monotone in the frustration F = 1 - mu | 3 violating pairs: 4 D6 (distance 1) against 3 A8 and 2 A9 + D6 (distance 2), and 2 D12 (distance 2) against A17 + E7 (distance 3) | **refuted**, narrowly | refuted, probability about 0.6 |
| D2: Spearman correlation between the distance to Leech and h at least 0.8 | 0.850 | **held** (nothing new: expected from Theorem B of Chenevier–Lannes) | held, about 0.9 |
| D3: the depth ranking of article 1 is monotone in the distance to Leech | 62 violating pairs; 8 A3 is at distance 2 from Leech and is the shallowest of all | **refuted** | refuted |
Not run, as announced: R1, and the control with T_3.

Distances (to 8 A3, to Leech): 24 A1 (1, 1); 12 A2 (1, 2); 8 A3 (0, 2); 6 D4 (1, 2); 6 A4, 4 A5 + D4, 4 A6, 2 A7 + 2 D5, 4 D6 (1, 3);
3 D8 (2, 3); Leech (2, 0); the others (2 or 3, 4 or 5). Farthest from Leech (distance 5): A17 + E7, A24, D24.

## Reading
- With the 24 eigenvalues reproduced exactly, the tool chain of `dim24/` (Gram matrices, orders, neighbours) is checked end
  to end against the literature.
- The graph distance to Leech follows the Coxeter number roughly (D2), but the depth of zeros does not follow the distance
  (D3): the depth is governed by the signed coordinate h - h* (the coefficient of the Delta term), not by how far the lattice is from Leech. This is
  the same conclusion as section 2 of `../NOTE_PLUS_LOIN.md`: one coordinate, and it is not a graph distance.

## What this does not show
Anything new about the matrix; anything about T_3 or other primes; anything about the 22 directions invisible to the Epstein
zeta function (their eigenvectors are in the matrix, but no invariant was tested against them).

## Second implementation, in Rust only (25 December, at the owner's request)
`kneser_rs/` redoes the 23 rows without PARI: its own lattice reduction, short-vector search, root-system naming and
neighbour construction, and orbits under the Weyl group alone (5 to 17 527 orbits per lattice). Every decision is taken in
exact integer arithmetic. Result: **23 rows, 0 difference** with the first implementation, in about 190 seconds
(`out/step3_rust_rows.txt`, `out/step3_rust_log.txt`).
- **Leech row, enumerated** (`kneser24 <grams> none global`, 522 s, `out/step3_rust_leech.txt`): all 199 017 000 pairs of
  vectors of norm 8 are listed and sorted by class mod 2L; every isotropic class holds 0 or 24 pairs; 98 280 classes give a
  rootless neighbour and 8 292 375 give 24 A1. This uses a three-line lemma written in the code (two vectors of norm 8 in
  the same class are equal, opposite or orthogonal, because the minimum is 4). On the first 40 000 classes the same counts
  were obtained by two slower routes that do not use the lemma (19 937 and 1 086).
- **Analysis** (`src/bin/analyse.rs`, `out/step3_rust_analysis.txt`): with the 24 rows all enumerated, S1 to S6 pass; mass
  symmetry holds on all 576 pairs; each of the 24 published eigenvalues makes the determinant vanish modulo 12 primes whose
  product exceeds the Hadamard bound, so it vanishes exactly; D1, D2, D3 as above (3 pairs, 0.8497, 62 pairs).
- Inputs that still come from the earlier steps: the 24 Gram matrices and the 24 group orders (`out/niemeier24_orders.txt`).
- Same producer as the first implementation: this is a second code, not an independent verification, and the Leech part
  and the analysis in Rust were written after the verifier's report below, which does not cover them.

## Verification (25 December 2026, `../verify_agy_step3/REPORT.md`)
A verifier of another model family (agy, Gemini), with its own C program written before reading mine: rows D24, 3 E8, 8 A3,
24 A1 recomputed (two of them also by a direct scan of all 2^24 classes), and **the whole Leech row obtained directly**
(98 280 and 8 292 375), which I had only by symmetry and row sum. Row sums, mass symmetry on all 576 pairs, characteristic
polynomial, eigenvectors, graph, distances, Spearman 0.8497, D1 (3 pairs), D3 (62 pairs): identical. Six mutants caught.
Eigenvalues: 24 of 24 equal to the list in `LITTERATURE.md`; 12 of them rederived by the verifier, the other 12 not checked
against a source by it. Corrections made above after its report: the third pair violating D1 (I had attributed all three to
4 D6; the third is 2 D12 against A17 + E7, so "narrowly" rests on two lattices, not one); the wording on the Leech row and
on which control tests it; "signed h - h*" instead of |h - h*|. Also noted: `out/step3_output.txt` logs 21 of the 23 rows
(D24 and D16 + E8 were computed in the trial run just before; 566 seconds in all). No tier is set.
