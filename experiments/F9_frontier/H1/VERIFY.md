# H1 independent verification (adversarial), 2026-12-14

Verifier: independent agent, after session crash. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/h1verify/
Status: COMPLETE. Verdict: ACCEPT WITH NOTES (see section 6).

## 1. Hand checks of the setting
- Coxeter table (from standard Niemeier list; A_n: n+1, D_n: 2n-2, E6/E7/E8: 12/18/30): all 23 root rows match the
  RESULT table; 19 distinct h {0,2,3,4,5,6,7,8,9,10,12,13,14,16,18,22,25,30,46}. CONFIRMED (to be cross-checked against code).
- theta = E_12 + kappa Delta, kappa = 24h - 65520/691: from q^0, q^1 coefficients, CONFIRMED.
  c = 691 kappa/65520 = (691*24h - 65520)/65520; c(0) = -1, c(2) = -32352/65520 = -674/1365, c(3) = -219/910. CONFIRMED.
- Targets: c<0: log(1/|c|) + 2 pi i k; c>0: log(1/c) + i pi(2k+1). CONFIRMED.
- c_{p,k} = (1 + p^{11k} - 2 p^{5.5k} cos(k theta_p))/k >= (p^{5.5k}-1)^2/k > 0 (Deligne). CONFIRMED; so |Lambda| <= S.
- Theorem B Euler factor: g_p(-x) = (1+x)(1+p^11 x)/((1+alpha x)(1+beta x)) = local factor of
  zeta(s)zeta(s-11)L(Delta x lambda,s)/(zeta(2s)zeta(2s-22)). CONFIRMED.
- Lemma PM device: Re l_p(-y e^{i phi}) - Re l_p(-y) = 2 sin^2(phi/2) sum_k (-1)^k c_k y^k W_k. CONFIRMED.
  Analytic bound: with (1+p^{5.5k})^2 <= a p^{11k}, sum_{k even} k^2 c_k y^k <= a * 2q^2/(1-q^2)^2, c_1 y >= b q;
  condition 2 a q/(1-q^2)^2 < b, monotone in p. CONFIRMED.
- Tail eps for Krawczyk: sum_{p>P} sum_{k>=2} c_{p,k} p^{-k sigma} <= a/(2(1-q)) * P^{1-2u}/(2u-1). CONFIRMED (integral bound).
- L(Delta,s) tail 2 N^{7-s}/(s-7) via |tau(n)| <= d(n) n^{5.5} <= 2 n^6. CONFIRMED.
- Niemeier table in niemeier.py: SYSTEMS list matches the standard list (Conway-Sloane Table 16.1 as I know it; e.g. D16E8, E8^3
  h=30; A15D9 h=16; A11D7E6 h=12; A7^2D5^2 h=8; D10E7^2 h=18); code asserts rank 24, common h, 24h roots. CONFIRMED.
  (Verifier note: I checked from the standard formulas and my knowledge of the list; the book itself was not opened either.)

## 2. Code review (proof steps vs code)
- common_f8.py is byte-identical to F8_decisive/A3_leech_sup/common.py (diff). CONFIRMED.
- h1lib.Lsum: tail uses s.lower() (worst case), bound 2N^{7-s}/(s-7) valid for |tau(n) lambda(n)|. OMEGA is Omega with
  multiplicity (correct for Liouville). CONFIRMED.
- it4 Q_encl: W_k recursion k + 2 sum_{j<k}(k-j)cos(j phi) checked by hand for k = 1,2,3; tail
  sum_{k>K} k rho^k <= (K+1) rho^{K+1}/(1-rho)^2 valid since c_k k <= (1+p^5.5)^{2k}. analytic_ok matches the stated
  inequality; monotone in p, so 'first p0 that passes => all p >= p0' is sound. CONFIRMED.
- it4 refine_root: bracket is F(s_neg) > w > F(s_pos) with Arb comparisons (strict, ball-aware). CONFIRMED.
- Theorem B logic: max-principle monotonicity of H_p, PM at s_pos for all p => Re Lambda <= F(s_pos) < w = Re w_k for all k.
  Lower via IVT + Kronecker/Hurwitz with f(u) = 1 + c exp(Lambda_u(z)), f -> 1 + c != 0. CONFIRMED.
- it7 Hup: branch and bound with mean-value bound f(mid) + |f'(I)| r; every box either pruned with ub <= best or split;
  returned best = max of pruned ub >= true max. Children cover the parent (radius inflated 1e-7 rel.). theta range
  [0, 6.2832] covers a period. dlog_g derivative formula checked by hand. RIGOROUS up to one nit: best is stored as a
  Python float of ub.upper() (round-to-nearest, could lose ~1e-17); margins rhs - U are >= 1.6e-4 (it10 output), so
  harmless. NIT.
- Lemma H: |Re(e^{-i phi} l_p)| <= m_p for p >= PCUT; conjugate target via phi -> -phi (real coefficients); other k excluded
  by |Im w_k| >= 3 pi > S. Max principle gives monotonicity in sigma. CONFIRMED.
- Krawczyk (it7 lower): the constant K = R - w is an acb ball including the tail ball (2 eps per component, which contains the
  complex disk of radius 2 eps) and is passed with its radius into krawczyk(); Jacobian is an interval enclosure over X;
  contains_interior test standard. Tail: sum_{p>P} l_p(x_p) = e^{i phi}(T - E2) - (k>=2 terms), |E2|, |k>=2| <= eps with
  theta_t = phi + pi. eps formula re-derived. CONFIRMED.
- Reduction (F8 A3 CERTIFICATE section 2): upper direction is pointwise (no closure needed); lower is Kronecker
  (continuous form) + Hurwitz; the non-vanishing of f transfers to c != -1 since f -> 1 + c. CONFIRMED.
- assemble.py: lower ends floored, upper ends ceiled at 10 (or 33) decimals from 15 (45) digit strings; sound (the
  15-digit midpoint string differs from the certified point by <= 5e-15, far below the 1e-10 rounding). CONFIRMED.

## 3. Re-runs (scratch dir, producer files untouched)
- Lower (Krawczyk) h = 2 at Tier X root - 1e-6 = 12.5690737590: certified, r = 1e-3, eps = 1.49e-10 (matches it8). Planted
  faults: at sigma + 1e-4 (above sigma_up) Krawczyk fails; target pushed outward by 1e-3: fails. REPRODUCED.
- Lower (Krawczyk) h = 9 at 12.0340685849287: certified, theta2 = 5.20589856, theta3 = 5.07800713, r = 3e-3, eps = 1.19e-5
  (identical to it8). At sigma + 1e-4: fails. REPRODUCED.
- Upper (hull exclusion) h = 2, PCUT = 60, sigma_c = root + 3e-5 = 12.5691047590: certified, U = 0.705665735860 < rhs =
  0.705679596707 (margin 1.39e-5), identical to it7_upper_output. Negative: at root - 2e-5 exclusion fails
  (U - rhs = +3.56e-5); with phi rotated by 0.3 it fails (U - rhs = +0.034). REPRODUCED.
- Lemma PM machinery (v_lemma.py): Q_encl agrees with the direct float difference quotient
  (Re l(-y e^{i phi}) - Re l(-y))/(2 sin^2(phi/2)) to 1e-10 at 8 test points (p = 2, 3). PLANTED FAULT: with c_{2,1}
  scaled by 0.3 (so Q(0) > 0) the cover FAILS (255 boxes), restored it holds (7 boxes, max Q <= -0.0023, as recorded).
  analytic_ok(2, 12.194) = False, analytic_ok(3, 12.194) = True, analytic_ok(2, 12.569) = True, as recorded.
  This is a stronger negative control than the producer's mirrored-curve one (which is a hand-evaluated number that
  never exercises lemma_cover on a failing input). NOTE (minor gap in producer's controls, now closed here).
- Upper (hull exclusion) h = 9, PCUT = 400, sigma_c = root + 1e-5 = 12.0340885849287: certified, U = 3.14252149395 <
  rhs = 3.14269565985 (margin 1.74e-4), identical to it10 output (3.142521494 < 3.142695660). Negative: at root - 2e-5
  exclusion fails (U - rhs = +6.7e-4); phi* + 0.3 fails. REPRODUCED. The final bracket for h = 9 is therefore
  [12.0340685849, 12.0340885850] as claimed (lower from Krawczyk, upper from hull).
- it4_closed.py re-run (in scratch, cwd so the producer's json is not overwritten): F(20) controls and the h = 2 bracket
  reproduce digit for digit (s_neg/s_pos ...586809.../...588810...; Lemma PM analytic for all p >= 2). Full output (h = 2, h = 3
  with p = 2 cover 7 boxes max Q <= -0.0023282, c = -0.99 control 17.7406399245574710937852461822273..75) is IDENTICAL to
  it4_closed_output.txt (diff, timing lines excluded). REPRODUCED.

## 4. Independent cross-checks (own code, mpmath 40 digits, own tau via (E4^3 - E6^2)/1728, N = 2500; Tier X)
- S(12.8) via the L-quotient: 0.6357958272474691620002715 (producer 0.635795827247469162000271669974). AGREES.
- S(12.8) via a DIFFERENT route (prime sum p <= 2500 + analytic tail a/(1-N^-u) N^{1-u}/(u-1), u = 1.8):
  S(12.8) <= 0.6379210 < log(1365/674) = 0.7056796. Theorem A therefore holds independently of the L-series machinery.
- F(s) - w at the midpoint of the producer's brackets (own L(Delta x lambda) series): 8.7e-24 (h = 2), 1.6e-22 (h = 3),
  sign change at +-1e-8 as expected; agreement limited only by my truncation N = 2500. AGREES.
- Lemma PM grid (4000 points) at the h = 3 bracket, p = 2, 3, 5, 7, 11: argmax exactly at theta = pi. AGREES.
- Own Tier X hull root for h = 9 (own tau, mpmath S, primes < 400 by grid + golden max, tail by m_p, phi scanned
  +-0.06 around phi*): 12.034082401. Lies inside the certified bracket [12.0340685849, 12.0340885850]; it is (as it
  should be, since tail-by-m_p is the same over-estimate as Lemma H) at the zero crossing of the producer's PCUT = 400 bound,
  which from the two re-run points (margin 1.74e-4 at root+1e-5, -6.7e-4 at root-2e-5) is at about root + 3.8e-6 = 12.0340824.
  AGREES.

## 5. Literature check of the Coxeter table
- Wikipedia "Niemeier lattice" fetched (two chunks): rows Leech..A12^2 and A17E7, D10E7^2, D12^2, A24, D16E8, E8^3, D24
  agree with niemeier.py. The chunk boundary garbled the D8^3 / A15D9 rows (the extractor printed 14 next to A15D9, a
  one-column shift: h(A15) = h(D9) = 16 by formula, and D8^3 has h = 14). With the standard formulas (A_n: n+1,
  D_n: 2n-2, E: 12/18/30) and the code's assertion that every component shares one h and |R| = 24h, the table is
  CONFIRMED. As with the producer, Conway-Sloane Table 16.1 was not opened by me.

## 6. Verdict and notes
ACCEPT WITH NOTES. I tried to refute every step and could not. Theorem A (disk), Theorem B (closed form at z = -1 with
Lemma PM), Theorem C (hull exclusion upper / Krawczyk existence lower), the tails, inequality directions, log branches
(|P x| <= p^{11-sigma} < 1/2, principal log = series) and the reduction (as in F8 A3 section 2, c != -1 replaces the
'Lambda -> 0' argument by f -> 1 + c != 0) are sound. The numbers reproduce exactly for it4 (all), upper h = 2, 9 and
lower h = 2, 9, and agree with my own code where I could check them.
Notes:
1. NIT: Hup stores the box maximum as a Python float of ub.upper() (round to nearest, not upward). The error is ~1e-17
   per prime against margins rhs - U >= 1.4e-5, so no stated bound changes; for strict rigour use arb(ub.upper()).
2. GAP (closed here): the producer's Lemma PM negative control (mirrored curve) is a hand number and never runs the
   cover on a failing input; my planted fault (c_{2,1} * 0.3) makes the cover fail, so the cover can fail.
3. Inherited: sigma_low(Leech) is from F8 A3 (verified there). Theorem A only needs sigma*(Leech) > 12.8.
4. [L] items (Hecke, Deligne, Kronecker continuous form, Hurwitz, Krawczyk, Niemeier classification) are cited, not
   re-read, by the producer or by me. Novelty is correctly stated as "not found", not established.
5. Tightest certified separation in the strict order: h = 10 vs h = 8, sigma_low(10) - sigma_up(8) = 3.1e-6 > 0
   (holds, but it is the step most sensitive to any error in the bracket ends).
6. Equality of sigma* with the Tier X hull root, uniqueness of the Theorem B root and whether sigma* is attained
   remain open, as RESULT.md says.
CPU used by me: about 10 min (it4 re-run 55 s user, v_indep 400 s, cert re-runs and lemma checks about 90 s).
Scratch scripts: /home/xavkal/.claude/jobs/f03577c1/tmp/h1verify/{v_cert.py, v_indep.py, v_lemma.py} and their outputs.
