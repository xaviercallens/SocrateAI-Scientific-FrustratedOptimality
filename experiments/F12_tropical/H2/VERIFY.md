# F12-H2 independent verification (2026-12-15)

Verifier != producer. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/f12_H2/. Producer files not modified
(producer scripts were copied to scratch/prod before re-running, because they write their json next to themselves).
Written incrementally; the verdict is at the end.

## 1. Reading (done before any computation)
Files read line by line: ../HYPOTHESES.md (H2), RESULT.md, LOG.md, bainjet.py, it03_notricrit.py, it04_coex.py,
it06_mcc.py, it08_axis.py and all *_output.txt.

Proof checks (all redone by hand):
- Setting: A^2 C = 4 is covolume one; c/a = 2^(1/4) e^x; FCC at +X0, BCC at -X0. OK.
- Lemma 1 (i)(ii): substitution, OK. (iii): averaging argument OK; also numerically Theta'(+-X0) = 0 (my code).
- Corollary 3: V''(X0) = F_2 + u B_2, V'''(X0) = F_3 - u B_3, kappa = W/B_2. OK. Simpler form: kappa = F_3 + u_FCC |B_3| > 0
  directly from F_3 > 0, B_3 < 0, u_FCC > 0. Only the signs of F_3 and B_3 (and existence of the line) matter.
- Lemma T: bounds |phi'| <= 4/3 phi, phi'' <= 16/9 phi, |phi'''| <= 64/27 phi, p2, p3: OK. Monotonicity step
  (p_k(lambda phi) <= lambda^3 p_k(phi), lambda >= 1; lambda^3 e^{-pi a1 (lambda-1)(q2-N)} decreasing iff 3/a1 <= pi(q2-N)): OK.
  Minimal shells recomputed by hand: FCC 4 x (N,0) + 8 x (N/2,N/2), q2 = 2N; BCC 8 x (2N/3,N/3), q2 = 4N/3;
  the four leading closed forms are right (I rederived each). Wording slip: "|lead| e^beta increases for beta >= 2" is
  false for F_2 on 2 < beta < 4 (the lead is negative below beta = 4); harmless, beta >= 118 at a1 = 30.
- Proposition 4: correct. Two steps are left implicit and hold: (1) Rolle between x_n and X0 gives V''_{u_n}(xi_n) = 0,
  xi_n -> X0, hence V''_u(X0) = 0; (2) the "Consequence" (u_1 < u_FCC strictly, FCC wins on an interval of u) needs
  that V_u(x) - V_u(X0) is affine in u, so {u : FCC is a path minimiser} is a closed interval; it excludes a
  neighbourhood of u_FCC (cubic term) and everything above it (local maximum), so u_1 < u_FCC.
- Theorem 5 code: h and u(x) have the right signs (m = derivatives of Theta AT -x, so V' = p1 - u m1, V'' = p2 + u m2);
  a certified sign change of h + V'' > 0 on the whole ball X x u(X) + V''(X0) > 0 for u in u(X) proves the statement.
- Theorem 6: V''_{a,1}(0) = 2 Theta''(0), V''''/V = Theta''''(0)/Theta(0); negative quartic with V'' going from - to +
  at a_h = subcritical pitchfork (two barriers emitted for a > a_h). OK.
- lambda1 tail (it08): inequality chain and the two monotonicities are right (2/a < pi (N_F - N_B) holds for a > 9.2).
- bainjet.py: tail bound (ratio of consecutive terms decreasing, geometric majorant, lower end of the ball used),
  exact truncated composition, product formula: no error found. Comparisons are arb comparisons (true only if certain).

## 2. Re-runs of the producer scripts (scratch copy, cores 2,3)
it03, it04, it06: outputs identical to the producer's (diff, timings aside). it08: identical brackets and piece counts
(38 / 29403 / 32663 / 31516 / 34646), 6.1 CPU min. it05 (scratch tree with a read-only link to F11): 28/28,
max |c/a diff| 5.00e-11. it00, it01, it02, it07 not re-run (their content is covered by my own code below).

## 3. Independent code (mine; direct 3D lattice sums, no product formula, no jets)
v1.py (float64), v2.py (float64, global search on the path), v3.py / v3b.py (mpmath 60 digits + enclosure test).
- Roots (mpmath, direct sums) agree with every producer digit I computed: a_B = 1.49930531818143636563112736837755546634735,
  a_s = 13.7478973049124886373930841408570559876048, a_h = 9.86103202580436077755833632494785520821215,
  V''''/V at a_h = -1481.54108113248848877, zeros of V''''(0) at 8.17498826393862731756697640908 and
  53.6494689823079566080177108099.
- Five coexistence points: my u_1 and c/a differ from the producer's midpoints by less than the producer's own radii
  (|du_1| <= 3.2e-26, |d c/a| <= 4.6e-25); V' = 0 to 1e-30, equal energies to 1e-60, V'' > 0 at both wells,
  u_1/u_FCC = 0.68790, 0.71182, 0.76211, 0.80039, 0.82566.
- Counterexample hunt for the "no tricritical point" claim: 5020 values of a in [1, 400] (step 0.002 / 0.01 / 0.5):
  F_2 > 0 everywhere, F_3 > 0 and B_3 < 0 for a >= 1.49, W < 0 wherever B_2 < 0, one sign change of B_2 (near 1.4993).
  None found. B_3 e^beta / (128 beta/27) = 1.0686 at a = 8, 1.0011 at 12, 1.0000 from 20 on (tail lemma margin confirmed).
- Enclosure test of bainjet: 60 random balls in a (widths 1e-2, 1e-4, 1e-8; 128 and 300 bits; x = +-X0, 0, random),
  derivatives 0..4 against mpmath at a random interior a: 300 comparisons, 0 failures.
- Global minimiser on the path (grid of 2401 points, c/a in [0.65, 2.17], then Newton): at a = 11, 12, 16, 24, 40 the
  transition of the GLOBAL path minimiser away from FCC is at the producer's (u_1, c/a) (rel. diff <= 1.2e-13 in float),
  and nothing lies below the two wells there. Same at a = 120, 200, 400: jump*a = 1.0933, 1.0716, 1.0558,
  u_1/u_FCC = 0.84740, 0.85140, 0.85432 (producer's it07 numbers reproduced). Heuristic constants reproduced:
  t1 = 0.970522, c1 = 1.28578636, 0.85719091, 1.040276, N_F - N_B = 0.06937026.
- The 28 F11-E points: the global grid minimiser of my profile is within one grid step (1.5e-4 in c/a) of F11's c/a
  for all 28 (the producer's it05 only runs Newton from F11's value, which is a local check; see finding 4).
- Region a < a_c (not tested by the producer): 40905 pairs (a, u < 1), a in [1, 10.744], log u in [-40, -1e-4]: the
  path minimiser is FCC in all cases except a = 1.0 exactly (15 ties broken by rounding: theta_FCC(1) = theta_BCC(1)).

## 4. Findings
1. [minor, wording] Headline "the BCT branch never detaches continuously from FCC or BCC" is proved for GLOBAL path
   minimisers only (Proposition 4 says so). A LOCAL minimum does pass continuously through FCC at u_FCC (transcritical
   exchange) and continues on the side c/a > sqrt2: at u = 1 my scan finds three wells on the path also beyond a_s
   (a = 16: c/a = 0.9795, 1.1892, 1.4438; a = 30: 0.9439, 1.1892, 1.4982). So on the path u_FCC and a_s are exchange
   points, not spinodals in the sense "the well disappears"; "FCC spinodal" (section 2, it07) and "(a) three wells
   between a_h and a_s" should carry this remark (three wells exist on the path on both sides of a_s; between a_h and
   a_s they sit AT the cubic points). RESULT.md states the transcritical picture correctly in Proposition 4; only the
   short wordings are loose. Whether the c/a > sqrt2 well survives off the path is not addressed (scope).
2. [minor, untiered sentence] Section 2, first bullet "1 <= a < a_c: FCC for u < 1, BCC for u > 1" carries no tier.
   It is not certified; my float scan supports it for 1 < a < a_c; at a = 1 exactly it is false as written (tie for
   every u). The second half of that bullet (metastability for a < a_B, and inside (1/u_FCC, u_FCC)) is [B].
3. [minor] Lemma T wording "(beta >= 2)" for the monotonicity of |F_2 lead| e^beta (needs beta >= 4). No effect.
4. [minor, slight overclaim] Observation 7 "the path minimiser reproduces all 28" rests on Newton started at F11's
   c/a plus "below FCC and BCC": that is a nearby critical point, not a global path search. My grid search closes
   this (float): the 28 are the global path minimisers.
5. [disclosed gaps, confirmed as gaps] global minimality at the five coexistence points (Tier X; my grid agrees);
   uniqueness of zeros inside the 2e-12 windows; lines between the five a; everything off the path; [L] citation unread;
   asymptotics heuristic. All listed in RESULT.md section 4; none is presented as certified.
6. [note on the metric] The preregistered metric has no value. This is the honest outcome of a triggered kill; the
   replacement claim ("no zero of kappa on the FCC line for a >= 1") is certified as stated, with the sign of B_2
   unknown only inside the 2e-12 window around a_B, where the claim is conditional on B_2 < 0 and still holds.
No error found in any certified statement, no float presented as certified, no counterexample.

## 5. Verdict
ACCEPT WITH NOTES. H2(b) is false (kill legitimately triggered at a = 16 and 24, reproduced by independent code);
H2(a) holds; H2(c): u_FCC = F_2/|B_2| certified, a_t does not exist. Notes: findings 1-4 (wording / tier labels).
My computation: about 12 CPU min of my own code + 8 CPU min of producer re-runs, cores 2,3.
