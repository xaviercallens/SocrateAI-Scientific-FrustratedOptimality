# H4 adversarial verification (independent verifier, 2026-12-14, after session crash)

Scope: HYPOTHESES.md H4, LOG.md, RESULT.md, code. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/verH4/
Status: COMPLETE (written incrementally)

## Findings (appended as found)

### V1. Arb certificate re-run (it07/it08) — REPRODUCED
Re-ran arb_hessian.py (copy in scratch, 23 s CPU). All 14 lambdas, margins (A2 36.4925468248692 +/- 1.2e-14,
A3 39.8373771790728 +/- 4.6e-14), subdivision flags and controls reproduce byte-for-byte the values in RESULT.md/it07 json.

### V2. Independent check of the Hessian formula and isotropy (Prop. 2) — CONFIRMED for A2 at beta = 1
Own script (indep_hess.py): explicit glue lattice {(x,y) in A2* x A2*: x - y in A2} in orthonormal R^4 (det Gram = 1),
boosts exp(eps X), X = [[0,T],[T^T,0]], ||T||_F = 1, 3 random T, mpmath 45 digits, central differences h = 1e-9.
theta(1) = 1.296522346685630790324956 (= RESULT's reference); directional first derivative ~1e-19 (critical point);
second derivative 2.28847232763227 for all three random directions = Arb lambda_A2(1) 2.288472327632265584.
So the normalisation (which RESULT says was not re-derived by hand) and the isotropy are independently confirmed.
I also re-derived the trace formula by hand: q'' = 4(|T pR|^2 + |T^T pL|^2), q' = 4 pL^T T pR, sum over E_ij gives
16 b sum_k f_k'(b f_k' + (c/2) f_k); matches RESULT's formula.

### V3. Proof audit of Prop. 1-3 (by hand)
- Prop. 1: Poisson in dimension 2c gives theta_M(1/b) = b^c det(M)^{-1/2} theta_{M^-1}(b); with M^-1 ~ M this is
  b^c theta_M(b) as a function on moduli space, so local minimality at b transfers to 1/b. Correct.
- Prop. 2: W(R) acts trivially on R*/R, so (x,y) -> (w1 x, w2 y) preserves the glue lattice; V (x) V (outer tensor of
  absolutely irreducible reps) is absolutely irreducible for W x W with no invariant vector. Gradient 0 and Hessian
  scalar follow. Correct for irreducible R (A2, A3 are). Hessian definiteness is chart-independent at a critical point.
- Prop. 3 steps checked: (i) b f0'^2 >= 0 and |f0'| e^{pi b q0} non-increasing, f0 decreasing -> |T_0| <= D e^{-pi b q0}
  for b >= 1: correct. (ii) f_k e^{pi b q1} non-increasing, |f_k'| >= pi q1 n1 e^{-pi b q1}, sign algebra
  T_k = |f_k'|(b|f_k'| - (c/2) f_k): correct; bracket increasing in b: correct. (iii) dropped cosets have T_k >= 0
  (brackets certified positive); ratio monotone because q0 >= 2 qmin (2 >= 4/3, 2 >= 3/2): correct.
- Tail enclosure: a point with some |i_j| > N has |x_j| >= N (shift y_j in [0,1)), union bound over j, one-sided
  geometric bound and 2/(1 - e^{-a}) for the shifted full sums: valid upper bounds. f' tail via
  q e^{-pi b q} <= (2/(e pi b)) e^{-pi b q/2}: valid. mu from exact Sylvester test. Shell multiplicities exact (Fractions).
  Tail added as [0, t] (ball t/2 +/- t/2): rigorous. assert q1 < mu N^2 guarantees the minimal shells are complete.
- No float passed off as certified found in it07/it08. Minor: the c = 1 control and E8xE8 control tails are "crude"
  (factor 100 / 1000 not proved in code comments) but they are controls, not part of the claim.
Verdict on headline (3): local strict minimality of Lambda(A2), Lambda(A3) for every beta > 0 holds as stated (Tier B+C).

### V4. The 1.31e-10 residual of the preregistered (G,B) chart (it04, beta = 1.25) — confirmed as noise (was unverified)
LOG/RESULT attribute the it04 residual 1.31e-10 (> the 1e-10 prediction) to "conditioning noise" but hp_eval was only
run on file a (beta 1, 1.5, 3, 6). I re-evaluated best_p of beta = 1.25 (file b) with hp_eval.py's own mpmath/LLL code
(60 digits): theta - 1 = 0.1005264857873944741672286 vs reference 0.1005264857869950559020675, i.e. 4.0e-12 ABOVE the
reference (min norm 1.33333157). So the claim is right, but it was asserted, not checked. Note for the record: in the
PREREGISTERED chart the float metric is 1.31e-10, which misses "0 within 1e-10"; the 8.99e-15 headline value comes from a
different chart (it05, 60 starts) introduced after seeing it. That is disclosed in LOG but the metric_final should be
reported as "1.31e-10 (prereg chart, float; noise at 60 digits) / 8.99e-15 (it05 chart)", not 8.99e-15 alone. [overclaim, minor]

### V5. it11 ADE screen (exploratory, Tier X) — code read
Coset decompositions checked by hand: E6 = A2^3 glued by (111): f0 = phi0^3 + 2 phi1^3, nontrivial 3 phi0 phi1^2;
E7 = A7[0] + A7[4], E7*-coset = A7[2] + A7[6]; D_n via th2/th3/th4; E8 = E4: all correct. Signs at the values
printed are far above the stated 1e-8 float error (smallest |lambda(1)| is A6: -0.0195), so the A6..A8, D6..D8, E6..E8
non-minimality at beta = 1 is credible as Tier X. The E8 (c = 8, E8+E8) negativity for all beta is even provable
(b^4 E4(ib) increasing => b f0' + 4 f0 > 0, f0' < 0). Caveat stays: no Arb certificate for A6..D8, E6, E7.

### V6. it12 control
Re-read code and both outputs. The first run failed only on rel_diff_closed (6.2e-9 at beta = 6, 5e-12 at beta = 4)
from theta3^4 - 1 cancellation; the minimiser fields are identical between run1 and run2. The fix changes the
auxiliary check, not the tested quantity: legitimate. Weakness: the control can hardly fail (r -> 1/r symmetry makes
r = 1 a critical point by construction and the 1-D problem is classical), so it validates the code path, not the claim.

### V7. Independent c = 2 global scan (own code, different parametrisation) — CONSISTENT
tu_scan.py: q = 2 pR^2 + 2 m.n, pR = (m2 - U m1 + T n1 + T U n2)/sqrt(2 T2 U2) (gives Z^4 at T = U = i, reference
theta reproduced to 1e-16 at all 7 betas). Grid 184 points of F (T2 <= 4, beyond the producer's 3) squared (~17k
pairs per beta), Nelder-Mead polish of the 5 best. For all 7 betas the minimum is at (T,U) = (omega, omega) up to
T1 -> -T1, with (ref - best)/ref between 1.2e-15 and 5.7e-15. No point below the reference.
Cusp gap (RESULT: "argued only heuristically"): it closes trivially at the tested betas. Q_T (x) Q_U contains
u (x) v with norm 1/(T2 U2), so theta - 1 >= 2 exp(-pi b /(T2 U2)); this exceeds ref(b) once T2 U2 > 1.65 (b = 1),
1.31 (b = 1.25), and less for larger b. Since U2 >= sqrt(3)/2, every point with T2 > 1.9 (or U2 > 1.9) is above the
reference at every tested beta, so the grid T2, U2 <= 3 plus this bound covers F x F (still Tier X: a grid is not a proof).

### V8. Not completed
- Independent finite-difference Hessian for A3 (6-dim mpmath enumeration) was killed by my 20-min timeout with no output.
  A3 rests on the same (A2-validated) formula code, on it03's float check and on the Arb run, not on a second
  independent check.
- c = 3 global: not re-run. Producer's own data: 24 starts, 2 betas; the c = 3 float metric 1.06e-11 (GB chart) is a
  POSITIVE (below-reference) residual that was not checked in high precision. It is far below the 1e-9 kill threshold.
- My CPU: about 30 min (slightly above the ~25 min guideline, mostly the T,U scan and the aborted A3 check). cert2.py was not touched.

### V9. Literature
An alphaXiv search (Narain moduli, enhanced symmetry point, partition function, local minimum) returned the same set
RESULT lists (Chu-Jung 2610.22633, Luo-Wei, Benjamin et al., 2612.03720, 2307.13745, ...). No all-beta local-minimality
statement was found, but Ginsparg-Vafa / one-loop extrema literature and the Coulangeon-Schurmann "designs => critical
points / local minima of theta" line were NOT read; the W x W Schur argument is the Narain analogue of the
Coulangeon design argument and is very likely known in spirit. Novelty must stay "not established".

## Verdict: ACCEPT WITH NOTES
Endorsed: Lambda(A2) (c = 2) and Lambda(A3) (c = 3) are strict local minima of theta on Narain moduli space for every
beta > 0 [Tier B+C; A2 also independently confirmed by finite differences at beta = 1]. Global minimality at c = 2 for
the 7 tested betas: Tier X, confirmed by an independent scan; c = 3 global: Tier X, thin (2 betas, 24 starts).
Notes: (1) report the preregistered-chart metric (1.31e-10, noise at 60 digits, verified here) beside 8.99e-15;
(2) "about 1600 starts" is about 1840 (1400 + 420 + 24); (3) novelty not established (Coulangeon-Schurmann and string
literature unread); (4) the it12 control cannot really fail; (5) it11 non-genericity is float-only.
Status: COMPLETE
