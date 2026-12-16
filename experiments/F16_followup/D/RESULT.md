# F16 / D result: continuing the dimension-5 gap (7/5 <= M_5 <= sqrt2)

Producer report, 2026-12-16. Prereg: ../PREREG.md section D (goal, route, metric, kill unchanged).
Log: LOG.md (9 iterations, it01-it09). Not yet independently verified. No novelty claim.
Tiers: [A] Lean, [B] exact rational certificate, [C] hand proof, [L] cited, [X] floating point.
Builds on F15_night/D (Theorem 1, Lemma B, Lemma L, Reduction R) and F13_conjectures/T2 (S1-S4), read first.
Notation as in F15_night/D/RESULT.md: Q = Gram(L), P = Q^{-1} = Gram(L*), N = squared minimum, raw meaning
before det-normalisation, normalised meaning divided (P) or multiplied (Q) by det^{1/5}. m(L) = min(N(L), N(L*)).

## Metric (prereg): certified upper bound U5 on M_5. Target 7/5, baseline sqrt2.

**U5 = sqrt2 = 1.41421356, unchanged.** Not lowered. Both routes named in the prereg (D1: vertex
enumeration; D2: certified branch and bound over Reduction R's thin polytope) were tried in reduced form;
neither succeeds within this track's iteration/compute budget (see below). One new exact fact was found
(it04) that reframes, but does not close, the gap.

## Kill status
Kill (a lattice in the Reduction-R polytope with m > 7/5 + 1e-9, certified exactly): **NOT triggered.**
Re-checked with a third independent [X] search method (it09, greedy hill-climbing of the raw product
N(P(lam))*N(Q(lam)) directly, 170 restarts across both cones) on top of F15's two methods (it08 SLSQP-ascent,
V4 LLL+Fincke-Pohst+tangent-LP): nothing above 49/25 = (7/5)^2 found. All three methods agree the maximum
found is exactly 49/25, at Bavard's Lambda_5.

## What was tried

**D1 (vertex enumeration) - abandoned, as F15 already found.** F15/D's it06 showed the true m on the exact
cone-tight face F_{2/5} is NOT maximised at a vertex of that face (the sampled maximum, at an interior point,
exceeded the vertex values). Re-confirmed here indirectly (it01-it02): Lambda_5 itself, which we now know sits
exactly on that face (it02, it03, it04), is not a vertex of the LP-vertex description used by it06/it01.
So the true maximiser of m on the relevant region is generically an interior point, not a vertex: vertex
enumeration alone cannot certify an upper bound.

**D2 (branch and bound) - not completed; cost estimate unchanged from F15.** F15/D estimated the Reduction-R
polytope (14-dim, thin in 4 resp. 9 directions at kappa = 0.392) needs > 1e8 interval boxes at margin 0.01
with zeroth-order bounds, "not attempted" that night. This track tried a cheaper idea first: exploit that a
SMALLER target U' (closer to sqrt2 than 7/5) needs only a THINNER slice of the polytope (kappa' closer to
0.4), which could be easier to bound with one Lemma-L-style quadratic estimate instead of full B&B. This idea
**fails**: it02-it04 show the actual candidate optimum, Lambda_5, already sits EXACTLY at kappa = 0.4 (the most
extreme, most degenerate slice) in its A5^3-cone representation - there is no "easy" thin slice strictly
between kappa=0.392 and kappa=0.4 that avoids the hard point; the hard point is already at the edge. So
narrowing U towards sqrt2 does not make the relevant region easier; if anything it has to include the single
hardest point from the start. No B&B was run (same cost estimate as F15, not re-derived or improved here).

## New exact fact (it02-it04) [B exact]

**Lemma E (Lambda_5 saturates Theorem 1's A5^3 certificate exactly).** In the A5^3-cone minimal-vector basis
S(A5^3) (15 vectors, common.py's `perfect_forms(5)["A5^3"]`), with
lam = (3/35, 3/35, ..., 3/35 [10 times], 1/35, 1/35, ..., 1/35 [5 times]) (exact, sum(lam) = 1):
P(lam) = sum lam_i v_i v_i^T has N(P(lam)) [raw] = 2/5 EXACTLY (= c(A5^3), the cone cap of Theorem 1, with
equality), det(P(lam)) = 32/16807 = (2/7)^5 exactly, and N(Q(lam)) [raw], Q = P(lam)^{-1}, = 49/10 exactly.
Hence raw product N(P)*N(Q) = 49/25 = (7/5)^2 exactly, and (normalising by det, which cancels in the product
by Theorem 1 step (iv)) normalised N(L) = normalised N(L*) = 7/5: this IS Bavard's Lambda_5 (matches it08/it10
of F15_night/D, which found this same lam numerically by SLSQP ascent and identified the resulting lattice's
shells as Lambda_5's).
This sharpens F15_night/D's it06 diagnostic, which sampled the same face (kappa = N(P(lam)) = 2/5 exactly) by
LP-vertex cutting planes and random convex combinations and reported "true m is at most 1.3889 ... far from
tight on its own face" (RESULT.md evidence list, it06). That statement is correct about the 3190 SAMPLED
points, but the face also contains Lambda_5 itself (true m = 7/5), which the sampling missed - a needle in a
haystack (it06's face has affine dimension 5 in Sym(5); it01 here re-confirms the same miss with a bigger,
independent sample of 630-640 points per kappa and found nothing above 1.386). This is a correction of scope
to an [X]-tier claim, not a correctness error in anything tiered [B] or [C].

**Attempted strengthening, refuted (it05-it08) [X].** If "N(Q(lam)) <= 49/10" held UNIVERSALLY over BOTH
cones' simplices (not just at Lambda_5), it would combine with the ALREADY PROVEN "N(P(lam)) <= 2/5"
(Theorem 1, F15_night/D) into a clean DECOUPLED proof that U5 = 7/5 - closing the gap exactly. Extensive
search (it05: 4000 Dirichlet samples/cone; it06: local perturbation around Lambda_5 at 4 scales; it07-it07b:
150 hill-climbing restarts in the A5^3 cone) found nothing above 4.9 for A5^3, consistent with this bound
there. But it08 (90 restarts in the D5 cone) finds N(Q(lam)) = 4.920333 at the D5-cone point F15_night/D
already knows (the "1.390907" point, it08/it11 there), REFUTING the universal decoupled bound. At that same
point the raw PRODUCT N(P)*N(Q) = 1.934621 stays under 49/25 = 1.96 (so the JOINT quantity is not violated,
only the naive per-factor split). This means any proof of U5 = 7/5 must bound the raw BILINEAR product
N(P(lam))*N(Q(lam)) directly and jointly over lam - it cannot be split into two separate, lam-independent
caps on N(P) and N(Q). This is exactly the non-convex structure behind F15's B&B cost estimate; this track
did not find a way to avoid it, only a cleaner, det-free restatement of what must be bounded
(max_lam N(P(lam)) * N(Q(lam)) <= 49/25, over the D5 and A5^3 simplices; A5 is excluded by Theorem 1 alone
since 5c(A5) = 5/3 < 49/25... check: 5/3 = 1.667 < 1.96, yes, so A5 cone cannot reach 7/5 even in the loose
per-factor sense and needs no joint argument).

## Evidence [X] (re-checks of the kill, independent methods)
- it09: direct hill-climbing ascent of the raw product N(P)*N(Q) (not of m via det-normalisation, avoiding
  that extra nonlinearity), 85 restarts/cone (some seeded at F15's known points, most fully random).
  A5^3: best = 1.960000000 (Lambda_5, matches it04 exactly). D5: best = 1.934621097 (matches F15's
  "1.390907" point exactly: 1.390907^2 = 1.934621). Nothing above 49/25 + 1e-9 in either cone, by this third
  method, agreeing with F15's it08 (SLSQP ascent) and V4 (independent LLL + Fincke-Pohst + tangent LP).
- it01: re-ran F15/D's it06_face.py cutting-plane-LP machinery at 8 kappa values between 0.392 and 0.4 for
  both cones; confirms this sampling method is too weak to find the known optimum anywhere in that range
  (max found never exceeded 1.386 for A5^3 even though Lambda_5, true m = 1.4, is IN that exact face at
  kappa = 0.4) - a cautionary finding about this diagnostic method, not new information about M_5.

## What is NOT shown
- U5 < sqrt2 is NOT shown. M_5 = 7/5 is NOT shown. The certified interval stays [7/5, sqrt2], exactly as
  F15_night/D left it.
- Lemma E (it04) is an exact fact about one specific point (Lambda_5); it is not a new bound on M_5 by
  itself. It explains WHY the obvious strengthening of Theorem 1 (sharpening the dyadic-trace cap per cone)
  fails in the simplest (decoupled) form, and gives the precise joint inequality
  (N(P(lam))*N(Q(lam)) <= 49/25 for all lam in the D5 or A5^3 simplex) that a future certified argument
  would need to prove. That inequality is NOT proved here; it08's counterexample to the decoupled version
  shows it cannot be proved by bounding each factor separately.
- No certified branch and bound was run in this track, and no sharpening of the ">1e8 boxes" cost estimate
  from F15_night/D was found; the "thinner slice near kappa = 0.4" idea that motivated it01-it02 does not
  reduce that cost, because the hardest point (Lambda_5) is already at kappa = 0.4, not strictly inside.
  First-order (Taylor) bounds on the joint product, which F15 flagged as a possible way to cut the box
  estimate, were not attempted here either.
- All [X] evidence here (it01, it05-it09) is finite search (random restarts, hill-climbing with a specific
  step schedule), not exhaustive; it05/it06/it01 specifically demonstrate that naive/weak search methods can
  miss the one point that matters by a wide margin (4.635 vs 4.9; 1.386 vs 1.4), so absence of a
  counterexample from a weak method is weak evidence. it07b/it08/it09 use a stronger method (3000-step
  hill-climbing, many restarts, several seeded at known optima) and do find the known optimum exactly, which
  is somewhat more reassuring, but still not a proof.
- Literature: no new reading this track; relies on F15_night/D's citations (Bavard, Berge, Poor-Yuen,
  Oggier-Liu-Liu, Voronoi/Martinet for the perfect-form classification).
- Nothing is in Lean.

## Reproduction (from this directory; NP = /mnt/data/xdev-cache/venv-jax-uv/bin/python -I;
prefix `taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`; all runs complete in well under 30 s)
```
$NP it01_face_scan.py 'A5^3' 0.392,0.394,0.396,0.397,0.398,0.399,0.3995,0.4 600   # ~3 min total, [X]
$NP it01_face_scan.py 'D5'   0.392,0.394,0.396,0.397,0.398,0.399,0.3995,0.4 600   # ~3 min total, [X]
$NP it02_lambda5_kappa.py                               # [X] float, reads F15_night/D/scratch/it08_*_best.npy
$NP it03_exact_lambda5_face.py                           # [B exact] rationalise + exact box search
$NP it04_exact_face_lambda5.py                           # [B exact] Lemma E: P, det(P), Q, N(Q) all exact
$NP it05_dyadic_slack_scan.py                            # [X] 4000 Dirichlet samples/cone, ~20 s
$NP it06_local_NQ_check.py                               # [X] local perturbation around Lambda_5, ~5 s
$NP it07_ascent_NQ.py 'A5^3' 60 11                        # [X] weak hill-climb, kept as a negative example
python3 -I it07b_ascent_from_lambda5.py                  # [X] 90 restarts, A5^3, ~9 s (needs it07_ascent_NQ
                                                           #  importable: run from this directory)
$NP it08_d5_NQ_ascent.py                                  # [X] 90 restarts, D5, ~11 s; finds the N(Q)>49/10
                                                           #  counterexample to the decoupled bound
$NP it09_product_ascent_both_cones.py                     # [X] 170 restarts total, final kill re-check, ~18 s
```
Everything reads F15_night/D/common.py and F15_night/D/scratch/it08_*.npy by path (read-only); nothing in
F15_night or F13_conjectures was written to or modified.
