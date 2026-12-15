# VERIFY_global_math.md -- adversarial verification, lens MATHEMATICS AND DOMAIN (2026-12-15)

Claim under test: runs/h4_global_t3e-4_fixed.{json,log,_out.json} (cert2.py, commit bc621bc logic) COMPLETE
(1 950 815 boxes, 546 059 closed, 429 349 infeasible, 0 failed, covered 2^35/2^35) proves Phi_3 >= 3e-4.
Verifier stance: try to refute. Written incrementally.

## 0. Run artefacts read
* config: beta 1.327152, t 3e-4, prec 80, R 4, cut 1e-8, nlam 16, split width, use_order true, minkowski3 true,
  root_lo (0.65625, 0.65625, 0, 0, -1.1875), root_hi (1.54296875, 2.375, 0.7734375, 0.7734375, 1.1875), abcmax 3.65,
  poisson1d default true, one_lam default true, fault absent (0).
* log: "analytic exclusion a<0.65625 : True", logF used 0.061042727608393, fault 0.0; level 35 split 0; RESULT complete=True.
* out.json: coverage_exact True, covered 34359738368/34359738368, failed 0.

## 1. Definition of Phi_3 and the reduction to the single-scale box problem (desk check)
* Paper Def. def:scale: Phi = inf_X F, F(x) = sup_{alpha>0} r_x(alpha), r_x(alpha) = log E_alpha(x) - log m_alpha,
  m_alpha = inf_X E_alpha. For lattices E_alpha(L) = theta_L(alpha), X = covolume-one lattices of R^3. The window is ALL
  alpha > 0, so it contains beta and 1/beta. (The Tier-X numbers in the paper are for the window [1/8, 8], which also contains both.)
* m_beta is an infimum over covolume-one lattices; FCC scaled to covolume one is one of them, so m_beta <= theta_FCC(beta)
  and r_L(beta) >= log theta_L(beta) - log theta_FCC(beta). Direction correct.
* 1/beta: m_{1/beta} = beta^{3/2} m_beta (reflection lemma, c(alpha) = alpha^{-3/2}; follows from Poisson
  theta_L(alpha) = alpha^{-3/2} theta_{L*}(1/alpha) and L -> L* being a bijection), theta_L(1/beta) = beta^{3/2} theta_{L*}(beta).
  Hence r_L(1/beta) = log theta_{L*}(beta) - log m_beta >= log theta_{L*}(beta) - log theta_FCC(beta). Direction correct.
* Gram of L* is G^{-1}; with det G = 1 (built in by c = N/D) G^{-1} = adj G. Checked the adjugate entries in forms():
  (bc-w^2, ac-y^2, ab-x^2, yw-xc, xw-by, xy-aw) for G = [[a,x,y],[x,b,w],[y,w,c]] -- correct cofactors.
  det G = c(ab-x^2) - a w^2 - b y^2 + 2xyw = 1  <=>  c = (1 + a w^2 + b y^2 - 2xyw)/D -- matches N/D in the code.
* Box functional: f(p) = log(1 + 2 sum_{z in Z} e^{-pi beta z^T G z}) over one vector per +-pair, Z finite: all omitted
  terms positive, so f <= log theta (both for G and adj G). Pool m = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3) against
  order (11,22,33,12,13,23): z^T G z correct.
* max(f_G, f_I) >= lam f_G + (1-lam) f_I for lam in [0,1] (lam = k/16 exact).
* theta_FCC: D3 has covolume 2, scaling by 2^{-1/3} gives covolume 1 and norms x 2^{-2/3}; theta_{D3} = (th3^3 + th4^3)/2
  (even-coordinate-sum vectors of Z^3); q = exp(-pi beta 2^{-2/3}). Tail bound: sum_{n>12} q^{n^2} <= q^{169} sum_k q^{27k}
  = q^{169}/(1-q^{27}); th4 tail enclosed symmetrically. Correct; the result is an Arb ball containing theta_FCC(beta).
* beta in the code is arb(float(1.327152)), i.e. the double nearest 1.327152; the statement is for that exact double and
  its exact reciprocal. Fine (any beta > 0 gives a valid bound).
=> Chain: for every L, Phi-integrand F(L) >= max(r_L(beta), r_L(1/beta)) >= max(f_G, f_I) - log theta_FCC(beta)
   >= lam f_G + (1-lam) f_I - logF. If this is > t on a cover of a set of Gram matrices that meets every GL3(Z) class
   (plus the analytic exclusion), then inf_L F(L) >= t, i.e. Phi_3 >= t (in fact Phi_3^W >= t for every window W
   containing {beta, 1/beta}). No error found in step 1.

## 2. Domain (DOMAIN.md) (desk check)
* Every PD form is GL3(Z)-equivalent to a Minkowski-reduced one (Seeber/Minkowski; standard). Reduced conditions used:
  a <= b <= c; k=2, x=(+-1,1,0): 2|g12| <= a; k=3, x=(+-1,0,1),(0,+-1,1): 2|g13| <= a, 2|g23| <= b;
  k=3, x=(s1,s2,1): a + b + 2(s1 g13 + s2 g23 + s1 s2 g12) >= 0. Each follows from f(x) >= g_kk with gcd(x_k..x_3) = 1.
  Re-derived: correct.
* Sign normalisation: e2 -> -e2 maps (g12,g23) -> (-g12,-g23); e3 -> -e3 maps (g13,g23) -> (-g13,-g23); the set of
  conditions above is invariant (the four (s1,s2) conditions are permuted). Flip e2 to make g12 >= 0, then e3 to make
  g13 >= 0 (does not touch g12). So g12, g13 >= 0, g23 free is a valid normalisation. Correct.
* abc bound: for n = 3 the diagonal of a Minkowski-reduced form is (lambda_1^2, lambda_2^2, lambda_3^2) (van der Waerden,
  true for n <= 4), and Minkowski II gives lambda_1 lambda_2 lambda_3 <= 2^3/vol(B^3) = 6/pi, so abc <= 36/pi^2 = 3.6476 < 3.65.
  Independent backup: the classical bound for reduced ternary forms abc <= 2 det (Gauss/Seeber) is even stronger, so 3.65 is safe
  under either citation. Minkowski I: a = lambda_1^2 <= (6/pi)^{2/3} = 1.5394 < 1.54296875 (Hermite gamma_3 = 2^{1/3} gives the
  stronger a <= 1.26).
* Root box: a <= 1.5394 inside; b >= a >= 0.65625 (else analytic exclusion), b <= sqrt(3.6476/0.65625) = 2.3576 < 2.375;
  0 <= g12, g13 <= a/2 <= 0.7697 < 0.7734375; |g23| <= b/2 <= 1.179 < 1.1875. c is not a coordinate (solved). So every
  reduced, sign-normalised Gram matrix with a >= 0.65625 has p in the root box. Correct.
* Analytic exclusion (a < 0.65625): the sublattice Z e1 gives theta_L(beta) >= sum_k e^{-pi beta a k^2} = (beta a)^{-1/2}
  sum_k e^{-pi k^2/(beta a)} >= (beta a)^{-1/2} > (beta 0.65625)^{-1/2} = 1.07126 > theta_FCC(beta) e^{3e-4} = 1.06326;
  asserted in Arb at run start (log line "analytic exclusion ... True"). Note it bounds r_L(beta) alone, which is enough.
  Note: a is |e1|^2 of the reduced basis = lambda_1^2; the exclusion actually holds for ANY lattice with a vector of squared
  norm < 0.65625, so no reduction subtlety. Correct.
* Positive definiteness inside boxes: where D = ab - g12^2 > 0 (certified) and a > 0, det = 1 > 0, Sylvester gives PD, so
  every point of a non-infeasible box with certified D > 0 is a genuine covolume-one Gram matrix (closing such points is
  harmless even if they are not reduced: over-covering is allowed).
No error found in step 2.

## 3. The 'infeasible' tests (critical point): proof plus two empirical attacks
Each test in process() was checked on paper against the conditions of section 2. A box is discarded only if EVERY point of it
violates one necessary condition of reduced, sign-normalised Gram matrices:
1. use_order, hi[1] < lo[0]: every b <= hi[1] < lo[0] <= every a, so b < a everywhere. Sound (strict).
2. lo[2] > hi[0]/2 (g12 > a/2 everywhere), lo[3] > hi[0]/2 (g13 > a/2), lo[4] > hi[1]/2 (g23 > b/2),
   hi[4] < -hi[1]/2 (g23 < -b/2). Exact dyadic float comparisons. Sound.
3. arb(lo0)*arb(lo1)^2 > 3.65: a b^2 >= lo0 lo1^2 > 3.65 everywhere, but a b^2 <= abc <= 3.6476 (b <= c). Sound.
4. minkowski3: the Arb enclosure of a + b + 2(s1 g13 + s2 g23 + s1 s2 g12) over the box ball is certainly < 0, so the
   condition f(s1,s2,1) >= c fails everywhere. Arb ball of the box: arb(mid, rad) with dyadic mid/rad, radius rounded up,
   so it contains the box. Sound.
5. use_order, enclosure of c (= N/D, D certified > 0, Arb jets) certainly < lo[1] <= b: c < b everywhere. Sound.
6. lo0*lo1*c_encl certainly > 3.65: abc >= lo0 lo1 c > 3.65 everywhere (a, b, c > 0). Sound.
All comparisons are strict and all constraints are closed, so boundary points are never discarded.

Empirical attack A (exact replay of the run's tree): split='width' makes the bisection tree independent of the bounds
(widest coordinate relative to the root range, first index on ties), so the leaf containing any point p can be found by
calling the run's own process() along the root-to-leaf path (scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/vgm_math/descend.py).
Points: reduced Gram matrices (brute-force Minkowski check over |x_i| <= 3, a >= 0.65625), drawn uniformly (1 505), pushed
onto constraint faces b=a, g12=a/2, g13=a/2, |g23|=b/2, g12=0, g13=0 (1 200), on the face b = c (800), and on the
minkowski3 faces a+b+2(-g13 +- g23 -+ g12) = 0 (800), plus Z^3, FCC, BCC, m.c.c.
Result: 4 309/4 309 points reach a 'closed' leaf, 0 reach 'infeasible', 0 'failed'. At every closed leaf the float value
F(p) = max(log th_G, log th_{G^-1})(beta) - logF (|z_i| <= 7) is > 3e-4 (0 violations). Special lattices: Z^3 closed at
depth 20 (F 3.03e-2), FCC depth 35 (F 9.199e-4), BCC depth 30 (F 9.199e-4), m.c.c. depth 33 (F 6.8454e-4, the Tier-X minimum).
Empirical attack B (random dyadic boxes): 4 000 random dyadic boxes, 3 485 declared infeasible by process(); 300 points
sampled in each (20% of coordinates on the box faces): 0 reduced points found.
=> I could not refute the infeasibility tests; the desk proof says they are sound.

## 4. Closing tests (math of the bound, as it bears on the chain)
* poisson1d closure: theta_L(beta) >= (beta a)^{-1/2}, theta_{L*}(beta) >= (beta D)^{-1/2} with D = (adj G)_33 = |e3*|^2
  (det 1). Interval comparison is 'certainly >'. Sound.
* Second-order closure: re-derived the covariance lemma (v^T Cov_w v = min_c sum w (v.m - c)^2, weights incl. the z = 0
  class with weight 1/T >= 1/T_hi; +-z merged into one class with weight 2e^s, exact since m is quadratic), the use of
  Wl <= sum wlo (gives a smaller, still valid matrix), the Lagrange remainder on the convex box (D > 0 certified so Phi is C^2),
  the Loewner congruence A^T C A, jet product/inverse rules for second derivatives, the ball-to-eigenvalue bound
  (mid LDL in Arb, radius by max row sum >= spectral norm of the symmetric error), and the separable minimisation in
  quad_lower (the -ga + mu/2 branch is used only when ga >= mu is certain; otherwise -ga^2/(2mu), always a lower bound;
  mu <= 0 branch: -sum ga + 5 mu/2). Valid.
* Nit (not a soundness hole in this run): quad_lower uses '-sum ga + 5 mu/2' also when mu is certainly > 0 but
  float(mu.mid()) <= 0. That is invalid for mu > 0, but it requires 0 < mid(mu) < ~5e-324 (float underflow), and the term is
  then < 1.3e-323 in size, far below any margin. Harmless; could be guarded by using 'mu > 0' alone.
* Same vector set Z (selG/selI) is used for the value, gradient and Hessian at a box, so f is one fixed C^2 function on the box.

## 5. Bookkeeping cross-check
out.json covered 2^35/2^35, failed 0, open_boxes None; log levels 0..35 with split 0 at level 35; not resumed from a
checkpoint (no 'resumed' line); config sha256 23676ddc... matches LOG.md; `git diff bc621bc -- cert2.py` is empty (the
working file equals the commit). The run used fault 0.0 (log line).

## 6. What exactly is proved (scope)
Conditional on (i) the cited Tier-L facts (Minkowski/Seeber reduction for n = 3 with diagonal = successive minima, Minkowski
II or the classical abc <= 2 det for reduced ternary forms, Poisson summation), (ii) correctness of python-flint/Arb, and
(iii) the code as read (no code-level audit beyond this lens; see VERIFY_global_code.md for that lens):
  for every covolume-one lattice L in R^3,
  max( log theta_L(beta), log theta_{L*}(beta) ) - log theta_FCC(beta) > 3e-4,   beta = double(1.327152).
Consequences: max(r_L(beta), r_L(1/beta)) > 3e-4 for every L, hence Phi_3 >= 3e-4, and also Phi_3^W >= 3e-4 for every window W
containing beta and 1/beta (e.g. [1/8, 8]). It is a single-scale-pair bound with FCC as the comparator for m_beta; it is
NOT a claim that Phi_3 is near 6.845e-4, nor an upper bound, nor anything about the minimiser (m.c.c. attainment stays Tier X).
Wording caveat: the statement should say "Phi_3 >= 3e-4 (strict > 3e-4 for the two-scale functional)", tiered as computer-assisted
with Tier-L domain lemmas, not machine-checked.

## Verdict (math/domain lens)
No error found in the chain definition -> two-scale reduction -> reduced domain -> analytic exclusion -> infeasibility
tests -> closing test. One harmless nit (float underflow branch in quad_lower). Accept with notes.
