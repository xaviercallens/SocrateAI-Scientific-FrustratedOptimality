# PREREG_HV — harmony and frustration of the 24 Niemeier lattices (frozen 25 December 2026, before any computation of
# automorphism orders, masses or components)

Written with AI assistance (Claude Code), on the owner's instruction of 25 December 2026 ("formalise la en Lean 4 et va plus
loin", then "fait 2 et aussi 3") after the literature verdict of `LITTERATURE.md`. This file is never edited; dated addenda only.

## 0. What is already known when this is written (so: what is NOT blind)

- Literature: the eigen-decomposition, the mass-weighted product, the projector (`LITTERATURE.md`, A and H). Read there:
  the smallest Minkowski–Siegel weight is about 2.42e-17 (the lattice E_24, root system D24), the largest about 0.426 (the
  lattice L_21 of the Conway–Sloane list), and L_20, L_21, L_22 together weigh about 0.906 (Chenevier–Lannes, p. 355).
- In this repository (`experiments/F21_niemeier/RESULT.md`, producer report of 18 Dec 2026, which I have just read): the
  Epstein zeta of a Niemeier lattice with Coxeter number h is Z_h(s) = K zeta(s) zeta(s-11) + (24h - K) L(Delta, s),
  K = 65520/691; rebel zeros (Re s > 12) are certified for h = 0 (left edge 12.7253) and h = 2 (12.4350), none found for
  the other h in the search box; a table of certified zero-free half-planes U(h).
- Nothing of dimension 24 has been computed in this folder except 21 Gram matrices and their root systems.

## 1. Definitions (fixed here)

- w(L) = 1/|O(L)|, with |O(L)| computed by us (PARI `qfauto`); mass = sum of w; mu(L) = w(L)/mass.
- **Harmony** H(L) = mu(L). (Lean: `harmonyEqMassShare`.) **Frustration** F(L) = 1 - H(L).
- h(L) = number of roots / 24 (0 for the Leech lattice); h* = 2730/691.
- **Direction "linked to Delta" — fixed here, before any number:** the eigen-direction of degree 1 (eigenvalue 4192830 of
  T_2), spanned by the function L -> h(L) - h* (Chenevier–Lannes, p. 356). Reason: the Epstein zeta function is the Mellin
  transform of the genus-one theta series, and theta_L = E_12 + 24 (h(L) - h*) Delta, so this is the only non-trivial direction
  the Epstein zeta can see. The other direction that carries Delta (degree 12, eigenvalue -98280) is not used.
- Signed coordinate: phi(L) = 1 - h(L)/h* (this is w_h of F21). Share of the squared norm of e_L along that direction:
  f2(L) = mu(L) phi(L)^2 / sum_M mu(M) phi(M)^2. Rest: F(L) - f2(L)... no: the shares of e_L are H(L) = mu(L) along the
  constant, f2(L) along the degree-one direction, and 1 - H(L) - f2(L) along the 22 others.
  (Derivation: cos^2(e_L, v) = w(L) v(L)^2 / sum_M w(M) v(M)^2 for any function v.)

## 2. Controls (any failure stops the round)

- K0 (formula): mass = |B_12|/24 x prod_{j=1}^{11} |B_{2j}|/(4j), in exact rationals. The same formula in rank 8 must give
  1/696729600, and in rank 16 must equal 1/(2 x 696729600^2) + 1/(2^15 x 16!).
- K1: the 24 root systems found are the 23 of Chenevier–Lannes, Table I.1, plus "none"; sum of w(L) equals the mass of K0 exactly.
- K2: sum of mu(L) h(L) = 2730/691 exactly.
- K3 (literature values): mu(D24) = 2.42e-17 to three digits; max mu = 0.426 to three digits; the three largest sum to 0.906.
- K4 (positive, rank 16): the same code gives mu = 286/691 and 405/691 for E8+E8 and D16+.
- K5 (negative): with h replaced by a random permutation of the 24 values (seed 20261225, 1000 draws), K2 must fail in at least
  990 draws.

## 3. Predictions

Owner's predictions of the brief, with what can already be said:
- **H1a** "A3^8 is the most harmonious": held iff argmax mu is the lattice with root system 8A3. Estimate: the literature says
  the maximum is "L_21"; I believe from memory, not from a read source, that this is 8A3. I expect: held.
- **H1b** "the order by H is the inverse of the order by depth": depth data exist for two lattices only (Leech, 24A1). The
  test is therefore reduced to mu(Leech) < mu(24A1) (the deeper lattice is the less harmonious). Estimate: the orders of the
  groups are about 8e18 and 4e15, so this holds; with two points it is nearly empty, and it is said here.
- **V1** (depth piecewise monotone in the Delta coordinate): **observation only, not a test** — I have read the table U(h)
  before writing this.
- **V2** (the other components add nothing): for the Epstein zeta this is a consequence of theta_L = E_12 + c Delta, not an
  empirical matter. Consistency check only: the five pairs of lattices with equal h must be given the same data.
- **V3** "Leech maximises |f_Delta|": in the signed coordinate phi it is **refuted by arithmetic before any computation**:
  |phi| = 1 for Leech and 10.64 for D24. For the share f2, to be computed: my estimate is mu(Leech) about 1.5e-5, far below
  lattices of large mass; **I predict V3 refuted for f2 as well, the maximum of f2 being at 12A2 or 6A4.**

New, by Claude, frozen here:
- **N1.** The total Minkowski–Siegel weight of the lattices with phi > 0 (h < h*: Leech, 24A1, 12A2) lies in [0.15 ; 0.40].
- **N2.** The total weight of the lattices with certified rebel zeros (Leech, 24A1) lies in [0.02 ; 0.05].
- **N3.** sum_L mu(L) phi(L)^2 (the mean squared Delta-coordinate of the genus) lies in [0.02 ; 0.2].
Each is held if the exact value falls in the interval, refuted otherwise. Rough estimates behind them: the weights 0.906 for
three lattices near h = 3, 4, 5, where phi = 0.24, -0.01, -0.27.

## 4. Not in this round

D1, R1, D2, D3 and the control "T_2 and T_3 have the same eigen-directions" need the full 24 x 24 neighbour matrix (step 3 of
the brief). They are not run, and nothing here replaces them. No new zero data are produced.

## 5. What a positive result would not show

That harmony or frustration in this sense is new (it is the mass, and one classical coordinate); that the weights say anything
about where zeros lie beyond the single number h; anything about lattices outside this genus.
