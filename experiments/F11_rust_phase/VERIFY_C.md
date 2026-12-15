# F11 Stage C -- independent verification (VERIFY_C.md)

Verifier: independent session (not the producer), 2026-12-15. Written incrementally.
Scope: PREREG.md Stage C, LOG_C.md, RESULT_C.md, rust/frustopt/src/{interval.rs, cert.rs, bin/cert_c.rs}.
Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/f11_vc/. Heavy commands under taskset -c 2,3 nice -n 10.

## 0. Progress log
- started: read PREREG, LOG_C, RESULT_C.
- sources match runs_c/sha_s1_main.txt (sha256sum -c: all OK). Rebuilt in a scratch target dir
  (CARGO_TARGET_DIR): release binary sha256 0ccaf938...f89076, identical to the recorded binary (reproducible build).
  cargo test --release: 24/24 pass.

## 1. Line-by-line review of interval.rs (outward rounding)
- +, -, *, /: round-to-nearest result, then next_down / next_up. RN error <= 1/2 ulp, so this encloses the exact result,
  including overflow (dn(+inf) = MAX < exact is still a valid lower end; hi = inf) and the subnormal range. Mul/div
  return ENTIRE on any NaN product (0*inf), and div returns ENTIRE when 0 is in the divisor. Neg is exact. OK.
- sqr, sqrt (lo clamped at 0, ENTIRE if lo < 0 or NaN), recip (both sign cases checked by hand), scale by an exact
  scalar, abs/mag/mig: OK. No FMA contraction in Rust by default, so the per-operation argument holds.
- Comparisons that decide closure: `lb.lo > target_hi` (strict, lower end against upper end of Phi*). OK.
- pi(): [PI, next_up(PI)] -- PI < pi < next_up(PI) is a known fact and the unit test checks it against the Machin
  enclosure. OK.
- Cody-Waite: LN2_HI has 32 significant bits (21 trailing zero bits), so k*LN2_HI is exact for |k| <= 1100. ln 2 - HI - LO
  in (0, 2e-26) to be re-checked in mpmath (section 5). The term k*eps is subtracted as a symmetric interval of radius
  |k|*2e-26*1.0000001, so the sign of eps does not matter. OK.
- exp_fast: |r| <= ln2/2 + tiny <= 0.3466; Horner without FMA; Higham bound gamma_32*sum|C_n||rm|^n + u e^0.35 is about
  5.2e-15 < 5.5e-15 (recomputed); Taylor tail 0.35^17/17! * e^0.35 = 7e-23 < 1e-22; variation 1.44 rho with e^0.36 =
  1.433. rho is a float difference with a relative rounding error of 1e-16, covered by the factor 1.0000001. Scaling by
  2^k1 * 2^k2 with |k1|, |k2| <= 520 (normal range), outward. Overflow branch v > 709 gives lo = 8e307 < e^709 = 8.2e307;
  underflow branch v < -720 gives hi = MIN_POSITIVE > e^-720. OK.
- Iv::exp(x) = [exp_fast(x.lo).lo, exp_fast(x.hi).hi] (monotone). OK.
- ln_point: mantissa m in [1/sqrt2, sqrt2], |s| <= 0.1716, 1 - s^2 >= 0.9706 > 0.97 (the code divides by 0.97), so the
  tail bound is valid; subnormal inputs pre-scaled exactly by 2^60. OK.
Verdict section 1: no soundness defect found in the interval layer.
- constants re-checked in mpmath (400 bits): ln2 - LN2_HI - LN2_LO = 1.16122e-26 in (0, 2e-26); LN2_HI has 21 trailing
  zero bits (32 significant bits); pi - PI = 1.2246e-16 > 0, next_up(PI) - pi = 3.2162e-16 > 0; e^709 = 8.218e307 > 8e307;
  e^-720 = 2.0e-313 < MIN_POSITIVE; Higham Horner constant recomputed 5.199e-15 < 5.5e-15; Taylor tail 7.08e-23 < 1e-22.

## 2. Line-by-line review of cert.rs and cert_c.rs (the mathematics of each closing test)
- Chart and jets: g33 = N/D reproduces det G = 1; adjugate entries (bc-w^2, ac-y^2, ab-x^2, yw-xc, xw-by, xy-aw) are the
  cofactors of [[a,x,y],[x,b,w],[y,w,c]]; m = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3) matches the order (11,22,33,12,13,23).
  Jet rules: product h = x_h y + x_i y_j + x_j y_i + x y_h; inverse h = -x_h/x^2 + 2 x_i x_j/x^3. Correct. Evaluated with
  interval inputs they enclose the jets at every point of the box.
- Poisson reduction: E_a = (theta_L(a) - 1) + a^{-3/2}(theta_L(1/a) - 1) = theta_L(a) + theta_{L*}(a) - 1 - a^{-3/2};
  Phi = log(T - 2) is increasing in T, so Phi >= Phi* <=> E_16 >= E_16(mcc). Correct.
- Truncation: c0 = 0, every omitted term is positive, so Phi_trunc <= Phi for any subset `sel` (float choice). Correct.
- Zeroth order: e1 alone gives Phi >= ln 2 + c1 g11 >= ln 2 + c1 hi[0] (c1 < 0). Mean-value enclosure q_box =
  q(p0) + sum_j dq(box)_j [-w_j/2, w_j/2]; the centre and half-widths are exact for dyadic boxes (box_ivs; root and local
  boxes are dyadic with at most ~35 + 9 significant bits, below 53). Correct.
- Tangent test (new): Phi_trunc = log sum 2 exp(c1 m.X_side) is a log-sum-exp of linear functions of X in R^12, hence
  convex; Phi_trunc(X(p)) >= Phi_trunc(X0) + U0.(X(p) - X0). F(p) = U0.X(p) has gradient U0.J(p0) = g (grad_at) and Hessian
  sum_l U0_l H_l(xi); the code encloses exactly that over the box (mt) and lower-bounds F(p) - F(p0) with the box QP bound.
  U0 is enclosed by `u`, so the true U0 is a member of every interval used. Correct.
- Covariance lemma (hess_lower): v^T Cov_w v = min_c sum w (v.m - c)^2 >= min_c sum wl (v.m - c)^2 for 0 <= wl <= w;
  wl = e.lo / S.hi <= e(xi)/S(xi). Using W' = wsum.lo <= sum wl in the denominator subtracts more, still a lower bound.
  Omitted (tail) vectors are dropped from the covariance (allowed: nonnegative terms). With the tail (local test) the
  first-order part sum U_l H_l also gets the tail term: |sum_l U_l^tail H_l| <= |c1| hmax Ht / S_lo, with Ht >= sum_tail
  e |m|_1, |m|_1 = (|z1|+|z2|+|z3|)^2 <= 3|z|^2 <= 9 n^2, count #{|z|_inf = n} = 24 n^2 + 2 <= 26 n^2 -> 234 n^4 e^{-c n^2};
  ratio of consecutive terms decreasing in n, < 1/2 at n0 = 5 -> sum <= 2 * first term. The smallest eigenvalue over the
  box: interval Gershgorin of X, or 1/(Gershgorin upper bound of the other side) since the sides are inverse. Correct.
- Taylor with Lagrange remainder on the convex box (D > 0 certified on the whole box before any jet is used). Correct.
- Box QP bound (new): re-derived. M' = Mmid - sI is PSD because s = min(lam, 0) <= lam <= lambda_min(Mmid) (lam certified by
  an interval LDL^T of Mmid - lam I with all pivots certainly > 0, or Gershgorin). D^T E D >= -h^T Rad h; s|D|^2 >= s|h|^2
  (s <= 0); convex part >= tangent at any float D* = -1/2 D*^T M' D* + (g + M'D*).D >= ... - sum |g + M'D*|_j h_j. All
  terms computed in interval arithmetic. Correct for every D* (D* need not be in the box).
- Isotropic bound: mu = lam - rho, rho = max row sum of the radius matrix >= ||E||_2; per-coordinate minimum of
  -ga t + mu/2 t^2 on [0,1]; the `-ga + mu/2` branch is used only when ga >= mu (exact float comparison); mu <= 0 branch
  -sum ga + 5 mu/2. The F8 underflow nit (branch chosen on mid(mu)) does not exist here (the Rust tests `mu > 0.0` on the
  certified lower bound). Correct.
- Infeasibility tests: identical in content to F8 items 1-6 of VERIFY_global_math.md section 3 (order b < a; 2|g12| > a,
  2 g13 > a, |g23| > b/2 via exact dyadic comparisons; a b^2 > 3.65; Minkowski-3 sign patterns via interval enclosure
  certainly < 0; g33 < g22 with g33 enclosed; a b c > 3.65). All strict, so boundary points are never discarded. abcmax 3.65 >
  36/pi^2 = 3.6476. Correct.
- Root box: g11 <= (6/pi)^{2/3} = 1.5394 < 1.54296875 (and Hermite 2^{1/3} = 1.26); g22 <= sqrt(3.6476/1.1640625) = 1.7702 <=
  1.78125; 0 <= g12, g13 <= 1.5394/2 < 0.7734375; |g23| <= g22/2 <= 0.8906. Analytic exclusion g11 < 1.1640625 holds for any
  lattice with a vector of squared norm < 1.1640625 (log line "analytic exclusion ... true", interval comparison). Correct.
- Local argument: every frontier box inside a local box gets the TRUE-Hessian test (pool |z_i| <= 4 + tail); boxes that
  meet the interior of a local box without being inside it are split, never closed; so a complete run with failed = 0 covers
  each local box l by Local leaves -> Hess Phi PD on l, l convex, p* in the interior of l (asserted with margin hj/4 in
  interval arithmetic, `assert!(ok)`), grad Phi(p*) = 0 (Theorem A [C]) -> Phi >= Phi(p*) = Phi* on l, equality only at p*.
  A missing mcc representative could only block closure (Phi = Phi* there), never create a false closure.
- Driver/bookkeeping: each level bisects every open box once at 0.5(lo+hi) (exact); covered = sum (closed+local+infeasible)
  at depth d * 2^{dm-d} in u128; complete requires an empty frontier, no cap stop and failed = 0. Every index is processed
  exactly once (atomic chunk counter; outs[i].unwrap() would panic on a gap). Main run not resumed from a checkpoint.
- Nit N1 (not a soundness hole in this run): tail_bounds forms Iv::point((n0 + 1)/n0) from a rounded quotient (6/5 is not a
  double), so the ratio check is unsound by a relative 2e-16. It matters only if the ratio is within 1e-16 of 1/2; the ratios
  here are about e^{-c*11} with c = 16 pi lam >> 1. Fix: Iv::point(n0+1)/Iv::point(n0).
- Nit N2: theta_bct_m1 / phistar rely on the F9-H2 BCT theta formula; verified independently below (section 4) by direct
  summation in Arb, so no consequence.
Verdict section 2: no soundness defect found; one cosmetic rounding nit (N1).

## 3. Re-runs (verifier binary built from the hashed sources, sha256 identical to the producer's)
| run | producer | verifier | match |
|---|---|---|---|
| phistar | [-57.903200951875881, -57.903200951875704] | same | yes |
| local k=16 s=0 | mu 12.23 / 6.67 / 6.52, interior true | 12.2293 / 6.6675 / 6.5243, interior true, all_ok | yes |
| s1 main (metric C) | complete, 2^80/2^80, 280743 eval, 85816 closed, 54460 infeasible, 96 local, 0 failed | identical (level-by-level log identical) | yes |
| NC-tight (delta 1e-4) | not complete, open 1.2915e-7, 284008 open boxes | identical | yes |
| NC 0.02 | not complete, open 1.837e-2 | identical | yes |
| planted fault (fault 0.04, delta 0.02) | "complete", 1253 boxes | identical | yes |
| N3 no local boxes | not complete, 10 open boxes at depth 100 | identical | yes |
| phi3 cross-check (F8 Phi_3 > 3e-4) | complete, 1784073 eval, 495115 closed, 396922 infeasible | identical, 347 s | yes |
Verifier outputs: /home/xavkal/.claude/jobs/f03577c1/tmp/f11_vc/runs/.

## 4. Independent Arb checks (python-flint 0.9.0, verifier's own evaluator, no producer code)
Evaluator /home/xavkal/.claude/jobs/f03577c1/tmp/f11_vc/arbphi.py: Phi(p) = log sum over |z_i| <= 4 (one per +-pair, x2)
of e^{-16 pi z.Gz} + e^{-16 pi z.G^-1 z}, plus a certified tail for |z|_inf >= 5 using lambda_min >= 4/tr^2 (det = 1,
AM-GM), 160 bits.
- Phi* by direct summation at the m.c.c. Gram G0 = B^T B (det G0 = 1 +- 5e-47): Phi* = -57.90320095187578507356154
  (+- 4e-24), equal to the producer's Arb value; theta_{G0}(16) = theta_{G0^-1}(16) (isodual); 8 shortest vectors of
  norm (1+sqrt2)/2 = 1.2071, then 4 of norm sqrt2 (both G0 and G0^-1). The BCT formula used by phistar() is thereby confirmed.
- The three representatives U^T G0 U (US of cert_c.rs) in Arb: (1.2071, 1.2071, 0.2071, 0.5, -0.5), (1.2071, 1.2071, 0.5,
  0.2071, -0.5), (1.2071, 1.2071, 0.5, 0.5, -0.2071), g33 = 1.2071. They lie on boundary faces of the reduced domain
  (g11 = g22 = g33; one Minkowski-3 condition holds with equality), which is harmless: the local boxes contain them in their
  interior (asserted in the run), whatever the domain.
- Theorem A cross-check: central differences in Arb at 400 bits with step 2^-60 give grad Phi(p*) enclosed in +-3.05e-29 for
  all 5 coordinates at all 3 representatives (the Hessian is of order 10). Not a proof; consistent with Theorem A.
- Audit A (Kill C audit, random): 2000 closed boxes drawn uniformly from the verifier's re-run reservoir sample (20000 of the
  85816 closed boxes) x (centre + 4 interior + 4 random corners) = 18000 points, plus 603 points of the 3 local boxes.
  Violations (Phi < Phi*, Arb lower end vs Phi* upper end): 0; undecided: 0; recorded box value above the Arb Phi: 0.
  min(Phi - Phi*) = 3.55e-9, min(Phi - recorded value) = 4.15e-7. (arb_audit_main.txt)
- Tree replay (strongest check of the infeasible region, which the producer did not sample): a harness linked against the
  same library (scratch crate descend/) follows the root-to-leaf path of a point through the run's own process() and
  bisection. Reduced, sign-normalised covolume-one Gram matrices (brute-force Minkowski check over [-3,3]^3, g11 >= 1.1640625):
  4131 interior points (two seeds, 2.06M candidates), 431 points on the faces b = a, 2g12 = a, 2g13 = a, 2|g23| = b, g12 = 0,
  g13 = 0, c = b, plus FCC and BCC: all 4564 reach a CLOSED leaf; 0 INFEASIBLE, 0 too deep. The 3 m.c.c. points reach LOCAL
  leaves (depth 80). Points within 3e-6..1e-3 of m.c.c. (not filtered for reducedness): 116 closed, 83 local, 41 infeasible
  (the 41 are non-reduced perturbations). Arb at all 4807 replayed points: Phi > Phi* certainly, except the three float
  m.c.c. points (Phi - Phi* = 0 within 1e-23, as expected).
- Mutation test of the audit's power (scratch copy of the crate, never the producer's files): dropping the chart curvature
  from the tangent test (an unsound bound) still yields complete = true (192703 boxes). The Phi > Phi* audit cannot see this
  (the claim is presumably true), but the recorded-LB check does: 1 point in 13500 has Phi below the recorded value, by 0.037.
  So the LB-vs-Phi check is the audit component with power against unsound bounds; its sensitivity is low (1/13500 here),
  which is why the line-by-line review (sections 1-2) carries most of the weight.
- Audit B (targeted, the boxes most at risk): a second harness (scratch crate tight/) re-ran the whole tree with its own
  level loop (counts again 85816 closed / 54460 infeasible / 96 local) and kept the 1000 closed boxes with the smallest
  recorded margin lb.mid - Phi*.hi (2.19e-11 .. 2.03e-6; all next to the local boxes). Each was audited at its centre,
  8 interior points and all 32 corners: 41000 Arb points, violations 0, undecided 0, recorded value above Phi (tolerance
  1e-12): 0. min(Phi - Phi*) = 1.10e-8, min(Phi - recorded value) = 9.3e-10. (arb_audit_tight.txt)
- Interval property tests re-run with the verifier binary: ivdump and fast-exp dumps byte-identical to the producer's;
  check_interval_arb.py 20000 lines 0 violations; check_fastexp_arb.py 40000 lines 0 violations (PASS).
- Bookkeeping: covered_numerator 1208925819614629174706176 = 2^80 exactly; min local mu on the 96 sub-boxes 11.088.

## 5. Findings
| # | severity | finding |
|---|---|---|
| F1 | nit | tail_bounds: Iv::point((n0+1)/n0) uses a rounded quotient (6/5); ratio test off by 2e-16 relative; irrelevant here (ratio ~ e^{-11c}, c >> 1). Fix: Iv::point(n0+1)/Iv::point(n0). |
| F2 | scope | Theorem A (grad Phi(p*) = 0) is a hand proof [C]; the Rust (+-1e-9) and verifier Arb (+-3e-29) gradients only corroborate it. The local argument needs it exactly. |
| F3 | scope | Domain lemmas (Minkowski reduction in dim 3 with diag = successive minima; Minkowski II) and Poisson summation are cited [L], same as F8/F10. |
| F4 | audit power | The Phi > Phi* audit (and Kill C as worded in PREREG: "float energy below the comparator") has no power against an unsound bound when the claim is true; the recorded-LB check has power but low sensitivity (mutation test: 1/13500). The soundness of the result rests mainly on the code review, now done twice (producer + this verifier). |
| F5 | wording | RESULT_C "Not yet independently verified" must be updated: verified by this file, with F1-F4. The novelty sentence stays open (literature review). |
No error that invalidates the certificate was found.

## 6. Verdict
ACCEPT WITH NOTES. As verified: for every lattice L in R^3 of covolume one, E_16(L) >= E_16(mcc), with equality only for
L = m.c.c. up to rotation, where f_16(r^2) = e^{-16 pi r^2} + 16^{-3/2} e^{-pi r^2/16}. Tier B (outward-rounded f64 interval
branch and bound, complete cover 2^80/2^80, 0 failed), conditional on [L] (Minkowski reduction/second theorem, Poisson
summation) and [C] (F9-H2 Theorem A: grad = 0 at m.c.c.). Only a = 16, only lattices.
Re-runs: main run, NC-tight, NC-0.02, planted fault, N3 and the Phi3 cross-check reproduce the producer's counts exactly from a
reproducible build (same binary sha256). Kill C not triggered (verifier Arb audit: 59603 points in closed/local boxes,
0 violations; 4564 reduced lattices replayed through the tree, 0 reach an infeasible leaf).
Nothing committed, pushed or deleted; no producer file modified (only this VERIFY_C.md written). Scratch:
/home/xavkal/.claude/jobs/f03577c1/tmp/f11_vc/ (arbphi.py, arb_audit*.py/txt, descend/, tight/, mut/, runs/).
