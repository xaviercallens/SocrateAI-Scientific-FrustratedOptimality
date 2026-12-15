# F12-H1 independent verification (adversarial verifier, 2026-12-15)

Written incrementally. Verifier scripts and outputs: /home/xavkal/.claude/jobs/f03577c1/tmp/f12_H1/ (scratch, not
committed). No producer file was modified. Tiers as in RESULT.md.

## 1. Reading of the proof of Theorem A (line by line)

- Lemma 1 (reduced basis): correct. v1 minimal, Gauss-reduced projection, lifts with |t_i| <= 1/2, the two sign
  flips give t2, t3 >= 0 while keeping |c| <= a/2 (c is not sign-normalised, and the root box keeps both signs).
  a >= 3/4 from |v2|^2 >= 1; D >= (3/4) ab. Checked.
- Lemma 2: inequality directions checked. N = D^(-1/3); N* <= (R_y/D) D^(1/3), so N* >= m0 implies
  R_y^3 >= m0^3 D^2 (D > 0). Formula for y^T G^-1 y rederived by hand (T^-T y = (y1, y2 - t2 y1, y3 - t3 y1)) and
  checked numerically against a matrix inverse (section 3). Bounds a < 0.871, b < 1.011, |c| <= 0.4355: correct
  (a^2 <= ab <= 4 Dmax/3 = 0.75806; b <= 0.75806/0.75 = 1.01075).
- Lemma 3: the 8 vanishing identities at P0 were redone by hand for x = (0,1,0), (1,-1,-1), y = (0,1,0), (1,1,0)
  (the others follow by the symmetry t2 <-> t3, a <-> b) and by my own exact Q(sqrt2) code on the Gram
  matrix/adjugate form: all 8 vanish, det G(P0) m0^3 = 1.
- Step 4 (local lemma): the mean value argument is valid (segment [P0, P] inside the convex box B; gradient
  enclosure over the whole of B; cover of the cube surface). The hand gradient formulas were checked term by term.
- Step 5: the Arb script redoes the recursion from the root; float leaves are hints only (a box absent from the
  table is bisected, a failed hint leads to all tests then bisection). Children share the same float midpoint, so
  coverage is exact. python-flint comparisons on balls are "certain" (checked: arb [0,1] > 0 is False).
- Conclusion 3.6: logically complete. No missing case found.

## 2. Re-runs of the producer's scripts (scratch copy, producer files untouched)

| script | producer's output | my re-run |
|---|---|---|
| it04_mccreps.py | 1 representative, P0 | identical |
| it07_local.py 1/400 | CERTIFIED, 965 direction boxes | identical |
| it06_certify.py leaves_0.0025.txt 1/400 | CERTIFIED, 74 785 leaves, 261 inside B | identical (all counts) |
| it10_tube.py 1/400 300 0 221 | CERTIFIED, 628 709 direction boxes | identical; piece 221 also certifies (the stated range is conservative) |
| it08_partc.py | table of 28 phases | not re-run as is; recomputed with my own code (section 4) |
| it12 (float B&B for (b)), it12 Arb certificate | float closes; Arb NOT obtained | not re-run (4 min + unfinished); status stays Tier X as the producer says |

Recorded outputs agree with the claims: it01 1.2e6 points, it02 1.04e7 evaluations, it03 380 + 1140 = 1520 runs,
max arc excess 8.51e-11, all counters 0.

## 3. Independent verification of Theorem A (own code, Tier B)

Scripts v_arb_bnb.py and v_local_ad.py (python-flint 0.9.0, 128 bits), sharing no code with the producer:
- Branch and bound with NO float hints: depth-first bisection from my own root box
  [0,1/2]^2 x [3/4, 0.875] x [3/4, 1.015625] x [-0.4375, 0.4375] (certified in Arb to contain the box of Lemma 2),
  all primitive vectors with entries in {-2..2} (61 primal, 62 dual), adaptive test order.
  r = 1/400: CLOSED, 162 899 nodes, 81 450 leaves, 246 inside B.
  r = 1/1000: CLOSED, 188 061 nodes, 94 031 leaves, 350 inside B.
  Only 13 tests are ever used (D, a>b, |c|>a/2, x in {(0,1,0),(0,0,1),(1,-1,-1),(0,1,-1)}, y in
  {(0,0,1),(0,1,0),(1,1,0),(1,0,1),(1,0,0)}).
- Local lemma by forward-mode automatic differentiation over Arb, with h_x = (x^T G x)^3 - m0^3 det G and
  h_y = (y^T adj(G) y)^3 - m0^3 det(G)^2 built from the full Gram matrix and its cofactors (not from the producer's
  simplified formulas or hand gradients). Exact vanishing of the 8 functions at P0 with my own Q(sqrt2) class.
  r = 1/1000: CERTIFIED (986 direction boxes; largest certified sup of J_k.W = -2.8e-4).
  r = 1/1600: CERTIFIED. r = 1/400 and 1/800: this unsimplified form FAILS (enclosures 2.4 times wider than the
  producer's); that is a limitation of my form, not a defect of the producer's certificate, which I re-ran at 1/400.
- So Theorem A holds through two chains: the producer's (1/400 + 1/400, reproduced) and mine (1/1000 + 1/1000,
  independent code). The dual formula R_y/D = y^T G^-1 y was checked against a numerical inverse (2000 points, 1e-14).
- By-product: a certified (weak) conical statement exists: for P in B(P0, 1/1000), some active h_k(P) <=
  -2.8e-4 |P - P0|_inf. The producer's slope c* = 0.1845 remains float only, as stated.

**Verdict on (a): Theorem A confirmed at Tier B. No error found.**

## 4. Independent counterexample search (Tier X, own code, about 18 min CPU in total)

Different parametrisation (6-parameter Cholesky factor, enumeration |x_i| <= 4, re-check with 6), arc excess by exact
inversion of the arc (bisection), not interpolation.
- 2.0e6 random Gram matrices: 0 / 0 (best min(N, N*) = 1.19184).
- Differential evolution on F_s = min(N, N* - s) + epigraph SLSQP polish, 46 values of s (21 over the whole range
  and 24 concentrated at the FCC and BCC ends, |s| in [0.050, 0.0693], which the producer's tube lemma and it12 do
  not cover): 2.77e6 evaluations, 0 / 0; at every s the polished optimum equals the arc optimum to 2e-15
  (max F - arc = 0.0, max arc excess 2.2e-16); s = 0 gives 1.2071067811865472.
- Neighbourhoods of FCC and BCC: orthorhombic (diagonal strain) grids at three scales (3 x 641 601 points each)
  and 4.8e6 general strains each: no lattice above the arc. Off the tetragonal lines the excess is strictly
  negative and quadratic in the strain (FCC: -3.6e-4, -3.5e-6, -3.2e-8 at strain 1e-2, 1e-3, 1e-4).
  Remark for a future proof of (b): at FCC the dual norm N* is stationary to first order on the whole 2-dimensional
  space of diagonal strains (BCC has only 4 pairs of minimal vectors, eutactic, not perfect), so the competition
  between tetragonal and orthorhombic directions is decided at second order there. This is why a first-order tube
  lemma cannot work at the FCC end, in addition to the second-basis reason given by the producer.

**0 counterexamples to (a) or (b).** (b) remains not proved; I agree with the producer's status.

## 5. Part (c)

- Sign: from V = (theta_L - 1) + u (theta_L* - 1), -log V/(pi a) -> min(N, N* - s), s = log u/(pi a), so the
  balance is N* - N = s. HYPOTHESES.md H1(c) has the opposite sign to its own "guiding idea" paragraph. Checked
  against F11 RESULT_E section 4 (u -> 0 gives FCC, u -> infinity BCC): the producer's correction is right.
- Recomputed from family_v2.jsonl with my own extraction (N and N* of the stored Gram matrix, then inversion of
  the arc, instead of the producer's bct() on Gram entries): 28 phases, all on the arc to 7e-14, kissing numbers
  8 and 8 for all, sign test 28/28, max |c/a error|: written 0.0656/0.0508/0.0773/0.1322, tropical
  0.0485/0.0238/0.0214/0.0207, post hoc law 0.00377/0.00054/0.00060/0.00112 (a = 12/16/24/40); a = 40 restricted
  to 0.5 <= u <= 2: 0.0057 and 0.00003. Identical to the producer's numbers. Kill (c) is triggered as reported.
- Gamma: p = 2 sqrt2 - 8/3 and f'' = 12 sqrt2 - 16 rederived by hand and by finite differences; the linearisation
  leading to N* - N = log u/(pi a - Gamma) rederived (uses N*(x) = N(-x) on the arc, x = log(c/a) - log 2^(1/4));
  Gamma = 31.556349. It is a heuristic two-shell law, post hoc, as labelled.

## 6. Findings

1. (minor, citation) RESULT.md 3.7 gives the title of Berge-Martinet, J. Number Theory 32 (1989) 14-42 as "Sur
   l'invariant d'Hermite dual". The literature review gives no title; a web search returns "Sur un probleme de
   dualite lie aux spheres en geometrie des nombres" for that reference. The title in RESULT.md is unverified and
   probably wrong. The content cited (max N N* = 3/2 in dimension 3) is consistent with gamma'_3 = sqrt(3/2).
   The Conway-Sloane statement (mcc = densest 3D isodual lattice) matches the DIMACS abstract of the 1994 paper
   and the Nebe-Sloane catalogue (abstract level only; full text not read by me either).
2. (minor, wording) "Theorem A restricted to isodual lattices (N = N*)": isodual implies N = N*, not conversely.
   Theorem A implies the Conway-Sloane density statement; the parenthesis should be dropped.
3. (minor, code) it10a_arcreps.py prints a stale "guess" with c = -4 tau/(2+tau)^2, which does not match the
   enumerated representatives; RESULT.md and it10_tube.py use the correct c = -4/(2+tau)^2 (exact check passes).
4. (minor, wording of the metric) The preregistered metric says "random reduced lattices"; it01 samples a box of
   parameters that is not exactly the reduced domain. Harmless: an enumeration that misses a short vector can
   only create false counterexamples, never hide one.
5. (gap, already disclosed) (b): no Arb certificate for the localisation, no result within 0.0085 of FCC (and,
   by duality, BCC), tube lemma only for tau <= 1.8458. My targeted searches at the two ends found nothing.
6. (scope) Novelty of Theorem A is not established; my one web search found no statement of
   max min(N(L), N(L*)) in dimension 3, which is not evidence of novelty.

## 7. Verdict

Accept with notes. Headline as verified: H1(a) is proved at Tier B (computer-assisted, two independent
certificates); H1(b) has no counterexample and is not proved; H1(c) fails as preregistered (wrong sign as written;
0.0207 > 0.01 at a = 40 after sign correction), and the post hoc Gamma law reproduces the 28 phases to the stated
accuracy.
