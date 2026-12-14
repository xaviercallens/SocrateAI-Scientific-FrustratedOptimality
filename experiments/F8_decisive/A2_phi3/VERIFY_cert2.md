# VERIFY_cert2.md -- independent adversarial verification of cert2.py (A2, Phi_3 lower bound)

Verifier: independent session (after crash), 2026-12-14. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/verify_cert2/ .
Producer files not modified. Long run (h3_global_*) not touched. Written incrementally.

## 0. Scope
Files read: cert2.py (478 lines), CERTIFICATE.md, DOMAIN.md, LOG.md (rows 9-16), PREREG.md (A2 section), run configs
h2e_ctl_neg_6.9e-4.json, h2e_ctl_fault_2e-4_t6.9e-4.json, h2e_l_6.84e-4.json, h2e_g_split_width.json, c2.json.
What is claimed: GLOBAL none (only Phi_3 >= 0); LOCAL Tier B: F_S >= 6.84e-4 on mcc +-0.0234 box (not a Phi_3 bound).

## 1. Proof-step review (line by line, before any re-run)

1.1 Reduction Phi_3 -> F. Phi_3 = min_L sup_alpha [log theta_L(alpha) - log m_alpha], m_alpha = inf over covolume-1 L.
  m_alpha <= theta_FCC(alpha) trivially (FCC is covolume 1): direction correct for a LOWER bound. Dual term:
  theta_{L*}(b) = b^{-3/2} theta_L(1/b) (Poisson), BCC* = FCC at covolume 1, so the 1/beta term equals
  log theta_{L*}(beta) - log theta_FCC(beta). OK. Any fixed beta (here the exact double 1.327152) is admissible.
1.2 f(p) = log(1 + 2 sum_{z in Z} e^{-pi beta m_z.G}) <= log theta_G: pool keeps one vector per +-pair (first nonzero
  coordinate > 0, line 122), all terms positive. OK. Same Z (selG/selI) is used for value, gradient and Hessian. OK.
1.3 det G = 1 with c = N/D: det = cD + 2xyw - a w^2 - b y^2 = N + 2xyw - aw^2 - by^2 = 1. OK. adj G entries and their
  order (11,22,33,12,13,23) checked against the m ordering (z1^2,z2^2,z3^2,2z1z2,2z1z3,2z2z3): OK. G PD on a box iff
  a>0, D>0 (det=1): D>0 is required by Arb before any evaluation (line 327). OK.
1.4 Jets: second partials of x*y and 1/x (lines 72, 89) are the full (not halved) second derivatives. OK.
1.5 Hessian identity Hess f = (pi beta)^2 A^T Cov_w A + sum_k u_k G''_k with w_z = 2e^{s_z}/T and the z=0 atom 1/T:
  rederived (dw_z = w_z(ds_z - sum_y w_y ds_y)). OK; code index contraction (CA, line 209-213) OK.
1.6 Loewner lemma: v^T Cov_w v = min_c sum w_z (v.m_z - c)^2 (w sums to 1 incl. z=0 atom). For ANY wlo <= w (termwise,
  even negative wlo), sum wlo (.)^2 <= sum w (.)^2 for each c, hence min_c too; the closed form
  S2 - mu mu^T / W needs W = sum wlo > 0. Replacing W by W' in (0, W] subtracts a larger PSD rank-one term: still a lower
  bound. C_lo is a CONSTANT matrix over the box (built from box-uniform lower weights), so
  A(xi)^T Cov(xi) A(xi) >= A(xi)^T C_lo A(xi) for every xi. Lemma VALID. Code: wl = (2 e.lower()/Thi).lower() with
  e an Arb enclosure of e^{s_z} over the box (mean-value form along p0->p, lines 175-179) and Thi upper bound of T: OK.
  Residual risk: Wl must be > 0 -- checked empirically in section 2 (Arb exp lower bounds of wide balls).
1.7 Taylor-Lagrange: Phi(p0+D) = Phi(p0) + grad.D + 1/2 D^T Hess(p0+theta D) D on the convex box (C^2 since D>0).
  M(box) is an entrywise enclosure of M(xi) for all xi; Hess(xi) >= M(xi) (Loewner, lam in [0,1] convex combination).
  OK.
1.8 Eigenvalue bound: X = Mid + E, |E_ij| <= rad_ij, symmetric => lambda_min(X) >= lambda_min(Mid) - ||E||_inf. OK.
  lambda_min(Mid) > lam certified by an Arb LDL^T of Mid - lam I with all pivots certainly > 0 (exact enclosure of the
  exact LDL without pivoting -> leading minors > 0). OK.
  FINDING F1 (minor, rigour gap): the Gershgorin FALLBACK (lines 271-273) is computed in DOUBLE arithmetic
  (float(Mid_ij), float sums) with slack 1e-9*(|g|+1e-12); the comment "(certified)" is wrong: when g ~ 0 with entries
  of size O(1), the rounding error ~1e-16*sum|M_ij| is not covered. Frequency/impact measured in section 2.
1.9 Box minimum of g'.delta + mu/2 |delta|^2 over [-1,1]^5: mu>0 branch exact per coordinate (d*=ga/mu clipped);
  the uncertain comparison falls back to -ga^2/(2mu), which is the unconstrained minimum (always a valid lower bound);
  mu<=0 branch -sum ga + 5mu/2 is the exact minimum of the separable model when mu <= min ga (all mu <= 0 included).
  OK.
1.10 theta_FCC upper: q = exp(-pi beta 2^{-2/3}), FCC = 2^{-1/3} D3, theta_D3 = (th3^3+th4^3)/2; tail
  sum_{n>12} q^{n^2} <= q^169/(1-q^27) ((13+k)^2 >= 169+27k), enclosed as [0,tail] (th3) and [-tail,tail] (th4). OK.
1.11 Analytic exclusion and 'poisson1d' closures: theta_L(beta) >= sum_k e^{-pi beta a k^2} = (beta a)^{-1/2} sum
  e^{-pi k^2/(beta a)} >= (beta a)^{-1/2}; dual: sublattice Z e3* of L* has norm (G^{-1})_33 = D. Monotone in a, so the
  single check at a0 = root_lo[0] covers all a < a0. OK. (These closures compare with the UNFAULTED thF.)
1.12 Domain (DOMAIN.md): Minkowski conditions used (a<=b<=c; 2|g12|<=a, 2|g13|<=a, 2|g23|<=b; a+b+2(s1 g13+s2 g23+
  s1 s2 g12) >= 0 for x=(s1,s2,1)) are correct standard conditions; sign flips e2->-e2, e3->-e3 give g12,g13>=0 and
  preserve reducedness. Second theorem: lambda1 lambda2 lambda3 <= 8/(4pi/3) = 6/pi, abc <= 36/pi^2 = 3.6476 < 3.65; a <=
  (6/pi)^{2/3} = 1.5394 < 1.54296875; b <= sqrt(3.65/0.65625) = 2.3584 < 2.375; |g23| <= 1.1875, g12,g13 <= 0.7715. OK.
  (The sharper Gauss-Seeber bound abc <= 2 det for reduced ternary forms is classical and true, so 3.65 is merely
  conservative.) Infeasibility tests (lines 310-333) all require violation at EVERY point of the box (float tests on
  exact dyadics or certain Arb comparisons); 'use_order' (b<a, c<b) and 'minkowski3' are consequences of reduction.
  ab^2 <= abc uses b <= c, which holds for every reduced form whether or not use_order is set. OK.
1.13 Cover bookkeeping: children halve one coordinate, depth +1, sum (closed+infeasible) 2^{Dm-d} == 2^{Dm} exact
  integer test, minwidth failures make complete=False. OK. Box midpoints are exact doubles (multiples of 2^-51 at most).

## 2. Re-runs and independent checks

2.1 Arb semantics probe (python-flint, prec 80): arb(-3, r).exp().lower() = 0.0302 (r=0.5) ... but for r=20 it is
  NEGATIVE (-0.0156): Arb exp of a very wide ball has a negative lower end. So wl = (2 e.lower()/Thi).lower() can be < 0.
  This is harmless for the lemma (it holds for any wlo <= w) PROVIDED Wl = sum wlo > 0; cert2 never checks Wl > 0
  (FINDING F2, rigour gap; if Wl <= 0 the subtraction -mu mu^T/Wl ADDS a PSD term and the Loewner bound is unsound).
  Also .lower()/.upper() return a rounded ball (radius ~2^-80 relative), not an exact endpoint: nit, effect ~1e-25.
  Instrumented counts of negative wl / Wl<=0 / Gershgorin fallbacks in the re-runs: see 2.4.

2.2 Negative-control ground truth (independent code, ar_eval.py, does not import cert2; G^-1 by cofactors/det with
  det computed, theta sums |z|_inf <= 7 with enclosed tail via certified lambda_min lower bound, theta_FCC by direct
  D3 sum with tail): F(mcc) in Arb = 6.845438469e-4 (enclosure width < 1e-18), det = 1 +- 2e-29; theta_FCC =
  1.062944330286015224 (+-6e-27) agrees with cert2's th3/th4 value 1.062944330286015. Float Nelder-Mead from 8 starts
  over the neg-control box finds no lower point (min 6.8454385e-4 at mcc). So the neg-control box rigorously contains
  a point with F = 6.8454e-4 < t = 6.9e-4 (gap 5.46e-6): a SOUND certifier can never close it. Control well posed.

2.3 Planted-fault control re-run (verifier driver drive.py = same BFS, instrumented copy c2v.py whose logic is
  byte-identical to cert2.py sha256 b2743dd2...): COMPLETE in 2 527 boxes (1 264 closed), 56 s -- reproduces LOG row 11
  exactly (2 527). Meaning of this control (analysis): the fault lowers log theta_FCC by 2e-4, so the faulted objective
  is F + 2e-4 >= 8.845e-4 > 6.9e-4 everywhere; for the FAULTED problem the statement is TRUE, and a sound certifier
  SHOULD close it. It therefore shows (i) the machinery can close a cover at that t when the margin is 2e-4, and (ii) the
  negative control flips when the comparator is wrong by 2e-4. It does not "detect" anything; LOG/CERTIFICATE wording
  "sound certifier wrongly closes -> control is sensitive" is acceptable only in that narrow sense.
  (A first-draft claim here, that the negative control is structurally blind to Hessian/remainder faults because
  Q <= 0, is WITHDRAWN: Q <= 0 is true, but the mcc point is the CENTRE of the root box and therefore lies on the
  splitting faces of all children; no child centre equals mcc, so remainder faults CAN close the control. Tested in
  section 4.)

2.4 Negative-control re-run (maxboxes reduced to 20 000, stops after the level that crosses it): NOT covered,
  28 071 boxes evaluated, 10 820 closed, 6 432 open, open volume 9.8e-2, 368 s wall on shared cores 2,3. Consistent with
  LOG row 11 (0.16% open at 62k). PASS (as it must, by 2.2 -- but see F3: passing is guaranteed by the mcc box alone).
  Instrumentation over fault (2 527) + neg (28 071) boxes: Gershgorin fallback used 0 times, Wl <= 0 never, negative
  wl never (min wl 3.1e-11). So F1/F2 are latent gaps with no effect on these runs (global boxes: see 2.5).

2.5 Harvest runs (instrumented, closed boxes recorded): (a) local mcc box t=6.84e-4, cap 12 000: 12 105 evaluated,
  2 833 closed, open vol 0.39 (partial, not a re-certification of the full 46 371-box run). (b) global root, split
  'width', t=6.8e-4, cap 12 000: 15 779 evaluated, 14 closed, ALL 14 by the 1D-Poisson analytic test (no Taylor
  closure yet at this depth), open vol 0.113, rest infeasible.
  Instrumentation on the global run: Gershgorin FALLBACK used on 2 984 boxes, Wl <= 0 on 2 796 boxes, negative wl on
  9 537 boxes (min wl -9.3e-10) -- none of these boxes closed. So F1 (float Gershgorin) and F2 (unchecked Wl > 0,
  negative Arb exp lower ends) are NOT merely theoretical: they occur on wide global boxes. They did not cause any
  closure here (enclosures are so wide that mu << 0), but a global certificate built by cert2 would rest on code paths
  that are not rigorous as written. Fix: clamp wl = max(wl, 0) (or skip the term) and require Wl > 0 (else mu := -inf);
  make the Gershgorin fallback an Arb computation (or return -inf).

## 3. Spot-check of closed boxes (independent code)
fl_check.py (numpy/scipy, does not import cert2; F with full theta sums |z|_inf <= 6, G^-1 by numpy.linalg.inv,
theta_FCC by direct D3 sum) on 23 closed boxes chosen with a fixed seed: 8 random + 1 largest + 1 smallest-LB from the
local run, same from the neg-control run (t = 6.9e-4: closed boxes adjacent to the true minimum, the most stringent
case), 3 random Poisson-closed boxes of the global run (no Taylor-closed global box exists at this depth).
Per box: 3 000 uniform points + 32 corners + centre, then L-BFGS-B from the best point, for
  (a) min F - t, and (b) min [Phi_trunc(p) - log th_FCC - LB] with the SAME vector sets and lambda as cert2 (direct test
  of the Taylor-Lagrange/Loewner bound, much tighter than (a)).
Results: (a) min F - t > 0 on all 23 (smallest 1.70e-5, neg-control box at depth 15); (b) Taylor slack > 0 on all 20
Taylor boxes (smallest 1.06e-5; for the box with LB - t = 6.6e-9 the slack is 5.0e-5). No violation.
Independent Arb (ar_eval.py, tails enclosed, det computed) at each box's float argmin of F: F_lo - t in [1.70e-5,
3.2e-4] for the 20 local/neg boxes and ~0.09 for the Poisson boxes; Arb and float agree to all printed digits.
Caveat: dense sampling cannot prove absence of violations; it is a refutation attempt that failed. All checked boxes
are small (depth 9-15, widths <= 0.047) -- the regime where the Hessian enclosure is tight; wide global Taylor-closed
boxes (where F1/F2 code paths live) could not be sampled because none closed within the CPU budget.

## 4. Planted LOGIC faults (verifier-built, scratch copies only) -- is the negative control meaningful?
Neg-control configuration (mcc box, t = 6.9e-4, true min 6.8454e-4 < t), cap 3 000 boxes:
* H1: eigenvalue radius added instead of subtracted (mu = lam + rho, a realistic sign bug in the remainder):
  COMPLETE in 3 boxes (root split once, both children "closed"). The negative control CATCHES it (it would report a
  false certificate). Independent sampling of the 2 closed boxes: F_min - t = -5.45e-6 and Taylor slack -1.1e-4
  (violations found). So the dense-sampling check of section 3 also has power against this fault.
* H2: mean subtraction dropped in the Loewner covariance (C = sum wlo m m^T, i.e. lemma misapplied): NOT complete
  (3 993 boxes, 318 closed, 82% open); sampling 14 of its closed boxes found NO violation (min slack 4.3e-5). So a
  genuinely unsound variant of the lemma is NOT detected by either control at this scale: the controls have limited
  power, and the correctness of the Loewner lemma rests on the written proof (checked in 1.6, valid), not on the
  controls.
Conclusion on the controls: the producer's planted fault (comparator lowered by 2e-4) only shows that the negative
control can flip; it is a weak and somewhat tautological control (the faulted statement is TRUE). H1 shows the negative
control is meaningful for remainder-sign bugs; H2 shows it is not a proof of soundness.

## 5. Verdict
Accept with notes. The mathematics of cert2 is sound as written in the docstring: reduction to F (1.1), truncation
(1.2), det/adjugate (1.3), jets (1.4), Hessian identity (1.5), Loewner covariance lemma (1.6, valid for any wlo <= w
provided sum wlo > 0), Taylor-Lagrange (1.7), eigenvalue bound and Arb LDL (1.8), box quadratic minimum (1.9),
theta_FCC upper bound with enclosed tail (1.10, confirmed by an independent D3 sum), analytic/Poisson exclusions (1.11),
Minkowski domain incl. 'use_order' and 'minkowski3' (1.12, Tier L citations, correct standard statements), cover
bookkeeping (1.13). Controls reproduce (fault: 2 527 boxes, complete; neg: open). 23 closed boxes: no violation under
dense float sampling + Arb.
Findings: F1 float (non-rigorous) Gershgorin fallback labelled "certified"; F2 no guard Wl > 0 / wl >= 0 although Arb
exp lower ends go negative on wide boxes -- both TRIGGERED thousands of times in the global run (never on a closed
box so far); both must be fixed before any GLOBAL certificate from cert2 (incl. the running h3_global_* job, which
uses the unfixed code) can be called Tier B. Nit: .lower()/.upper() are rounded balls, not exact endpoints (~1e-25).
Overclaim (minor): the planted-fault control does not "detect" anything (the faulted statement is true); H1 above is a
more informative control. The claimed LOCAL result (F_S >= 6.84e-4 on mcc +-0.0234) was not fully re-run (partial,
12 105 boxes, no violation); the GLOBAL status "no t > 0 certified" is correct and honestly stated.
Long run PID 3149183 not touched. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/verify_cert2/ (c2v.py instrumented copy,
c2h1.py/c2h2.py planted faults, drive*.py, fl_check.py, ar_eval.py, *.json, *.log). CPU used ~27 min on cores 2,3.
