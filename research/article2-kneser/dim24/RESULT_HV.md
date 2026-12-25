# RESULT_HV — harmony and the degree-one coordinate of the 24 Niemeier lattices (25 December 2026)

Producer: Claude Code (written with AI assistance). Protocol: `../PREREG_HV.md` (sha256 in `../PREREG_HV.sha256`, committed
before any automorphism order was computed). Exact rationals throughout. Proposed by the producer: tier B for the exact
identities, none set; a verifier of another model family has not looked at this. Nothing here is new mathematics: the weights
are the Minkowski–Siegel weights, and every statement below is a restatement or a reproduction of the literature
(`../LITTERATURE.md`).

## Controls: all pass (final run `out/hv_output.txt`)
- K0 mass formula: rank 8 gives 1/696729600 and |O(E8)| = 696729600 by our computation; rank 16 agrees with the two classes.
- K1: the 24 root systems are the 23 of the literature plus "none"; **the sum of 1/|O| equals the mass exactly**
  (1027637932586061520960267/129477933340026851560636148613120000000).
- K2: the mass-weighted mean of the Coxeter number is exactly 2730/691.
- K3: mu(D24) = 2.42e-17, largest weight 0.426, three largest 0.906: the three values read in Chenevier–Lannes.
- K4: the same code gives 286/691 and 405/691 in rank 16.
- K5 (negative): K2 fails for 1000 of 1000 random permutations of the Coxeter numbers.
- Added during the run: two methods for |O| agree on the 13 lattices where both ran.
K1 and K2 are also checked by the Lean kernel (`../lean/`, theorem `rank24Masses`) from the 24 integers found here.

## Results
| Root system | h | H = mu | phi = 1 - h/h* | share f2 along the degree-one direction |
|---|---|---|---|---|
| 8 A3 | 4 | 0.42583 | -0.0125 | 0.0011 |
| 12 A2 | 3 | 0.30451 | +0.2407 | 0.2945 |
| 6 A4 | 5 | 0.17582 | -0.2656 | 0.2070 |
| 4 A5 + D4 | 6 | 0.05087 | -0.5187 | 0.2285 |
| 24 A1 | 2 | 0.03067 | +0.4938 | 0.1249 |
| 4 A6 | 7 | 0.00814 | -0.7718 | 0.0809 |
| 2 A7 + 2 D5 | 8 | 0.00263 | -1.0249 | 0.0461 |
| Leech | 0 | 1.515e-5 | +1 | 2.5e-4 |
| D24 | 46 | 2.42e-17 | -10.64 | 4.6e-14 |
The other 15 lattices are in `out/hv_output.txt`; their weights add up to 0.0015.

Verdicts on the frozen predictions:
- **H1a held**: the most harmonious lattice is 8 A3 (0.4258). It is also the one whose Coxeter number is closest to
  h* = 2730/691 = 3.951, so its degree-one share is the smallest among the heavy lattices (0.0011).
- **H1b held, and nearly empty** as written in the preregistration: mu(Leech) = 1.5e-5 < mu(24 A1) = 0.031.
- **V3 refuted** in both readings: the largest |phi| is D24's (10.64, against 1 for Leech), and the largest share f2 is
  that of 12 A2 (0.2945); Leech's is 2.5e-4. Claude's prediction "12 A2 or 6 A4" held.
- **N1 held**: weight of the lattices with phi > 0 (Leech, 24 A1, 12 A2) = 0.3352 (interval [0.15 ; 0.40]).
- **N2 held**: weight of the two lattices with certified rebel zeros (Leech, 24 A1; `experiments/F21_niemeier`) = 0.0307
  (interval [0.02 ; 0.05]).
- **N3 held**: sum of mu phi^2 = 60480/1009879 = 0.0599 exactly (interval [0.02 ; 0.2]).
V1 and V2 were not tests (see the preregistration). The five pairs of lattices with equal h are listed in the output.

Observation, not predicted: 1009879 = 13 x 131 x 593, and 131 x 593 divides the numerator of the Bernoulli number B_22.
This is what the Siegel–Weil formula in degree two leads one to expect for a second moment; it is not derived here.

## Log of the run, with the failures
1. Three lattices (D24, A24, Leech) were not reached by the neighbour walk when the construction script ran; they were built
   directly (`build_missing3.py`). Its first run stopped on an assertion: my count of norm-4 vectors was doubled
   (`out/build_missing3_v1_FAILED_count_doubled.txt`). The walk, left running, later reached A24 and Leech as well
   (`out/niemeier_gram.json` now holds 23); the direct constructions are the ones used.
2. First run of `hv.py`: **controls K0 and K4 FAILED** (`out/hv_output_v1_FAILED_K0.txt`): the code divided |B_12| by 12
   where the preregistration says 24. Code corrected to the preregistered formula; stopped and restarted.
3. Second run stopped by the end of a session (`out/hv_output_v2_STOPPED_session_end.txt`).
4. Third run: **PARI `qfauto` ran out of stack on D12+D12** (`out/hv_output_v3_...`). **Deviation from the preregistration**,
   which named `qfauto`: for the lattices with large root systems the order is computed as |W(R)| times the number of
   diagram automorphisms that map the lattice to itself (exact; `aut_chamber` in `hv.py`). A first version had an index
   bug, caught at once by the comparison with `qfauto` on 24 A1 (`out/hv_output_v4_...`). For 6 D4, `qfauto` used 13 GB
   and was stopped (`out/hv_output_v5_...`); the count is done on the glue code (2160 of 33 592 320).
5. **The order of the Leech group is the literature value**, 8 315 553 613 086 720 000, not computed here. K1 would fail
   with any other value, since the other 23 orders are computed.
6. Orders obtained by `qfauto` in runs 2 and 3 were reused from a cache (`out/orders_qfauto_cache.json`), same code, same
   Gram matrices.

## What this does not show
That harmony or frustration is a new notion; anything about the 22 other eigen-directions (the 24 x 24 neighbour matrix
was not computed: D1, R1, D2, D3 and the T_2 / T_3 control are not run); anything about zeros beyond what the single
number h already says.

## Verification requested
Recompute the 24 orders with another tool (Magma, GAP, or the tables of Conway–Sloane), and check the nine Lean statements
for adequacy. Tier decisions are Xavier's.
- Paths of this machine in three kept error outputs were replaced by `<repo>/`.
