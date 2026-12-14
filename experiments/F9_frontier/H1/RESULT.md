# H1 RESULT: the Niemeier spectrum of sup Re rho, and Leech as its unique maximiser

Status: NOT killed. Metric 23 of 24 (the maximum possible). Parts (a), (b) proved with certified constants; part (c) is not
falsified and is upgraded from a Tier X conjecture to certified brackets of width 2e-5; (d) is a one-line corollary.
Tiers: [C] proved here, [L] cited (exact statement given; sources not re-read here unless said), [B] Arb (python-flint, 256 bit,
enclosed tails), [X] floating point. Nothing here was re-run by an independent verifier.

## 0. Setting
L even unimodular of rank 24, N_2(L) = 24 h roots (h = Coxeter number, h = 0 for Leech).
[L] Hecke: theta_L lies in M_12(SL_2(Z)) = C E_12 + C Delta, E_12 = 1 + (65520/691) sum sigma_11(n) q^n. Comparing q^0, q^1:
theta_L = E_12 + kappa Delta, kappa = 24h - 65520/691. [C]
With Z_L(s) = sum_{n>=1} a_L(n) n^-s (a_L(n) = number of vectors of norm 2n; the Epstein zeta function is 2^-s Z_L(s), same zeros):

    Z_L(s) = (65520/691) zeta(s) zeta(s-11) (1 + c(h) G(s)),  G = L(Delta,s)/(zeta(s)zeta(s-11)),  c(h) = (691*24h - 65520)/65520   [C]

for Re s > 12 (F8 CERTIFICATE section 0-1 notation: G = prod_p g_p(p^-s), l_p = log g_p = -sum_k c_{p,k} x^k with c_{p,k} > 0
[L Deligne], m_p(sigma) = -l_p(p^-sigma) > 0, Lambda_sigma(z) = sum_p l_p(p^-sigma z_p) on the torus, S(sigma) = sum_p m_p = -log G(sigma)).
Zeros with Re s = sigma > 12: exp(Lambda_sigma(z)) = -1/c for z = (p^-it), i.e. Lambda = w_k,
w_k = log(1/|c|) + 2 pi i k (c < 0), log(1/c) + i pi (2k+1) (c > 0).
sigma*(L) = sup Re rho; phi(L) = sigma*(L) - 12.
Table of the 24 lattices: niemeier.py. [L] list of root systems (Niemeier; Venkov; Conway-Sloane Ch. 16, book not read; rows
compared with the Wikipedia page "Niemeier lattice", 22 of the 23 root rows seen). [C] checked by computation: rank sum 24, a single Coxeter
number per lattice, number of roots = 24 h. There are 19 distinct h: 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25,
30, 46; c(2) = -674/1365, c(3) = -219/910, c(h) > 0 for h >= 4, c(8) = 1399/1365 is the value nearest to 1.
Lattices with equal h have equal theta series, hence equal Z_L and equal sigma*.

## 1. Theorem A (Leech is the unique maximiser) [C + B]
For every Niemeier lattice L with roots, Z_L has no zero with Re s >= 12.8; hence sigma*(L) < 12.8 < 12.9263417... <= sigma*(Leech).
Proof. A zero at sigma + it gives Lambda_sigma(z) = w_k, so |w_k| <= |Lambda| <= S(sigma) <= S(12.8) for sigma >= 12.8 (S is
non-increasing: positive coefficients). [B] S(12.8) = 0.635795827247469162000271669974 +/- 8.5e-32 (it2_disk_output.txt; equals
the F8 value). [B] min over h >= 2 and k of |w_k| = log(1365/674) = 0.70567959670675307 (h = 2); for h = 3 it is 1.42437; for
h >= 4, |w_k| >= pi. So no w_k is reachable. The right inequality is the F8-A3 lower bound (not re-derived here). QED
Control: for h = 0 the target is w = 0 and the argument excludes nothing (computed, must be so).
Remark. This is a first-term (disk) argument; its content is that rootlessness (c = -1, target 0) is the only case governed
by the hole of the torus image; every other target sits at distance >= 0.7057 from 0.

## 2. Theorem B (h = 2, 3: closed form at the torus point z_p = -1) [C + B]
Let -1 < c < 0, w = log(1/|c|) > 0, and F(sigma) = Lambda_sigma(-1, -1, ...) = sum_p l_p(-p^-sigma). Then [C], from the Euler factors,
    exp F(s) = zeta(s) zeta(s-11) L(Delta x lambda, s) / (zeta(2s) zeta(2s-22)),  L(Delta x lambda, s) = sum lambda(n) tau(n) n^-s (lambda = Liouville).
Lemma PM(p, sigma): max_theta Re l_p(p^-sigma e^{i theta}) = l_p(-p^-sigma).
Claim: if F(s_neg) > w > F(s_pos) with 12 < s_neg < s_pos, and PM(p, s_pos) holds for every prime, then s_neg <= sigma*(L) <= s_pos.
Proof. Upper: H_p(sigma) := max_theta Re l_p(p^-sigma e^{i theta}) is non-increasing in sigma (maximum principle for the harmonic
function Re l_p on |x| <= p^-sigma). A zero at sigma + it, sigma >= s_pos, needs Re Lambda = w (for every k), but
Re Lambda <= sum_p H_p(sigma) <= sum_p H_p(s_pos) = F(s_pos) < w. Lower: F is continuous, so F(sigma_0) = w for some sigma_0 in
(s_neg, s_pos); then exp(Lambda_{sigma_0}(z)) = -1/c at z = (-1, -1, ...), and the Kronecker + Hurwitz argument of F8 CERTIFICATE
section 2(b) applies verbatim to f(u) = 1 + c exp(Lambda_u(z)) (not identically 0 because f -> 1 + c != 0 as Re u -> infinity):
Z_L has zeros with real part arbitrarily close to sigma_0. QED
Proof device for PM [C]: with y = p^-sigma, Re l_p(-y e^{i phi}) - Re l_p(-y) = 2 sin^2(phi/2) Q(phi),
Q = sum_k (-1)^k c_{p,k} y^k W_k(phi), W_k = (sin(k phi/2)/sin(phi/2))^2 in [0, k^2].
(i) analytic, all p >= p0: Q <= -c_1 y + sum_{k even} k^2 c_k y^k < 0 as soon as a 2q/(1-q^2)^2 < b, q = p0^(11-sigma),
a = (1 + p0^-5.5)^2, b = (1 - p0^-5.5)^2 (uses k c_k <= (1 + p^{5.5k})^2 and c_1 >= (p^5.5 - 1)^2, Deligne);
(ii) small p: Arb cover of phi in [0, pi], series cut at K with tail (K+1) rho^(K+1)/(1-rho)^2, rho = (1 + p^5.5)^2 y.
[B] results (it4_closed_output.txt, L-series summed to n <= 300000, tail 2 N^(7-s)/(s-7)):

| lattice | c | sigma_low | sigma_up | width | Lemma PM at sigma_up |
|---|---|---|---|---|---|
| A1^24 (h = 2) | -674/1365 | 12.569074758974051639092063148586809 | 12.569074758974051639092063148588810 | 2.0e-30 | analytic for all p >= 2 |
| A2^12 (h = 3) | -219/910 | 12.194126786027631872946518837020469 | 12.194126786027631872946518837040470 | 2.0e-29 | p = 2: cover, 7 boxes, Q <= -0.0023; p >= 3 analytic |

Not shown: that the root of F = w above 12 is unique, nor that sigma* equals that root exactly (only the bracket).
Controls: F(20) (closed form) = Euler partial sum over p <= 3000 within the enclosed tail 2.3e-30; the formula without the
Liouville twist disagrees (negative control). Fictitious c = -0.99: bracket 17.7406399245574710937852461822273..75 (large, as
predicted by the remark in HYPOTHESES.md; no lattice has this c). Lemma PM negative control: mirrored curve, Q_flip(0) = 1.3847 > 0.
Cross-check by a different method: the general machinery of section 3 gives for h = 2, 3 an existence point below and a hull
exclusion point above these brackets (12.5690737590 / 12.5691047590 and 12.1941258040 / 12.1944268040).

## 3. Theorem C (h >= 4: certified brackets from the convex hull of the torus image) [C + B]
For c > 0 the nearest targets are w_0 = log(1/c) + i pi and its conjugate.
Upper (Lemma H) [C]: if for one angle phi
    U(sigma_c, phi) = sum_{p < P} max_theta Re(e^{-i phi} l_p(p^-sigma_c e^{i theta})) + sum_{p >= P} m_p(sigma_c) < Re(e^{-i phi} w_0)
and S(sigma_c) < 3 pi, then Z_L has no zero with Re s >= sigma_c. (Each maximum is non-increasing in sigma by the maximum
principle; the conjugate target is handled by phi -> -phi; |Im w_k| >= 3 pi > S for the other k.) [B] maxima bounded above
by Arb branch and bound in mean-value form; P = 400; sum_{p >= P} m_p = S - sum_{p < P} m_p from the L-quotient.
Lower [C + B]: Krawczyk existence (same operator as F8-A3) of (theta_2, theta_3) with Lambda_sigma(z) = w_0, where z_p for
5 <= p < 60 is the float maximiser of direction phi*, z_p = -e^{i phi*} for p >= 60; the primes > 19997 are enclosed as
-e^{i theta_t} T + box(2 eps), T = sum_{p > 19997} m_p (L-quotient), eps = a/(2(1-q)) P^(1-2u)/(2u-1) >= sum_p sum_{k>=2} c_{p,k} p^{-k sigma}
(u = sigma - 11, P = 19997, q = P^-u, a = (1 + P^-5.5)^2). Then the Kronecker + Hurwitz argument gives sigma* >= sigma.
Certified brackets (final_table.md; lower ends rounded down, upper ends rounded up at 10 decimals):

| h | lattices | sigma_low [B] | sigma_up [B] | h | lattices | sigma_low [B] | sigma_up [B] |
|---|---|---|---|---|---|---|---|
| 4 | A3^8 | 12.0028812456 | 12.0028942457 | 13 | A12^2 | 12.0321698057 | 12.0321898058 |
| 5 | A4^6 | 12.0234663868 | 12.0234863869 | 14 | D8^3 | 12.0314841691 | 12.0315041692 |
| 6 | A5^4 D4, D4^6 | 12.0300460511 | 12.0300660512 | 16 | A15 D9 | 12.0300993625 | 12.0301193626 |
| 7 | A6^4 | 12.0327745938 | 12.0327945939 | 18 | A17 E7, D10 E7^2 | 12.0287639336 | 12.0287839337 |
| 8 | A7^2 D5^2 | 12.0338362090 | 12.0338562091 | 22 | D12^2 | 12.0263499781 | 12.0263699782 |
| 9 | A8^3 | 12.0340685849 | 12.0340885850 | 25 | A24 | 12.0247742449 | 12.0247942450 |
| 10 | A9^2 D6, D6^4 | 12.0338593480 | 12.0338793481 | 30 | D16 E8, E8^3 | 12.0225368210 | 12.0225568211 |
| 12 | A11 D7 E6, E6^4 | 12.0328235320 | 12.0328435321 | 46 | D24 | 12.0175955825 | 12.0176155826 |

Consequences, all certified by disjoint brackets [B] (assemble.py):
* complete strict order of sigma* over the 19 distinct theta series:
  h = 0 > 2 > 3 > 9 > 10 > 8 > 12 > 7 > 13 > 14 > 16 > 6 > 18 > 22 > 25 > 5 > 30 > 46 > 4;
* the least frustrated Niemeier lattice is A3^8 (h = 4), phi in [0.00288, 0.00290]; among h >= 4 the maximum is at h = 9 (A8^3);
  D24 is the second least frustrated; sigma* is monotone neither in h nor in |c(h)| (h = 9 beats h = 8 although c(8) is nearer 1);
* phi: Leech 0.92634, A1^24 0.56907, A2^12 0.19413, all others between 0.0028 and 0.0341.
[X] only: that sigma* EQUALS the root of the support-function equation min_phi [H_sigma(phi) - Re(e^{-i phi} w_0)] = 0
(it6_hullX_output.txt). The certified brackets contain that Tier X root and have width 2e-5, no more.
Controls (it9_controls_output.txt, h = 2, 3, 4, 9, 46): Krawczyk fails at sigma_up and with the target moved outwards by 0.05;
succeeds 1e-3 deeper; hull exclusion fails at sigma_low. A Krawczyk failure is not a proof of non-existence.

## 4. Corollary D (bridge inside the genus II_24) [C]
theta_L(i alpha) - theta_Leech(i alpha) = 24 h Delta(i alpha) > 0 for all alpha > 0 (Delta(i alpha) = q prod (1 - q^n)^24, q = e^{-2 pi alpha}).
So among Niemeier lattices the Gaussian energy at every scale is strictly increasing in h and Leech is the scale-optimal
element, while by Theorem A Leech is also the unique maximiser of the arithmetic frustration phi. Beyond the extreme element
the two orders are unrelated: energy is monotone in h, phi is not (section 3). The theta inequality is immediate and is
certainly known; I did not look for where it is stated (not verified).

## 5. What is NOT shown
* No independent re-run. The Leech bracket is inherited from F8-A3 (its second run was itself not independently verified;
  Theorem A only needs sigma*(Leech) > 12.8).
* [L] items not re-read here: Hecke (dim M_12 = 2, Euler product), Deligne, Kronecker (continuous form), Hurwitz, Krawczyk,
  the classification of Niemeier lattices. Theorem numbers: not verified.
* Whether sigma* is attained by a zero or only approached; uniqueness of the root in Theorem B; exact equality with the hull
  root in Theorem C.
* Nothing about lattices outside the genus II_24, nor about the lower zero-free structure inside (12, sigma*).
* Tier X scripts use floats for starting points and for the choice of phi*, theta_p only; every stated bound is Arb.

## 6. Prior art checked
* Sweep A/B/C files of this round (LIT_*.md) as summarised in HYPOTHESES.md: no sigma* for rank > 2 other than Leech (F8), no
  statement across a genus. Bombieri-Mueller and Bombieri-Ghosh: not read. Righetti arXiv:1506.05716 and
  Stroembergsson-Soedergren arXiv:1305.1333: read in the sweep, not re-read by me.
* One additional alphaXiv search in this test ("zeros of Epstein zeta functions of Niemeier / even unimodular rank 24 lattices right
  of absolute convergence"), titles and abstracts of 10 hits only: no paper on this question among them. This is not an
  exhaustive search; MathSciNet/zbMATH not searched. Novelty is therefore "not found", not "established".
* Method: the torus (Bohr) reduction, support functions of sums of curves and Kronecker + Hurwitz are standard; no priority is
  claimed for the method.

## 7. Files (all in this directory)
niemeier.py (+ _output), common_f8.py (unchanged copy of F8 A3 common.py), h1lib.py, it2_disk.py, it4_closed.py,
it5_lemma_controls.py, it6_hullX.py, it7_hullB.py (upper | lower | controls), assemble.py, *_output.txt, *.json,
final_table.md, LOG.md. Reproduce:
    PY="taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I"
    $PY niemeier.py; $PY it2_disk.py; $PY it4_closed.py; $PY it5_lemma_controls.py; $PY it6_hullX.py
    $PY it7_hullB.py upper; $PY it7_hullB.py lower; $PY it7_hullB.py controls
    H1_PCUT=400 H1_TAG=_tight H1_LADDER=1e-5,2e-5,4e-5,1e-4 $PY it7_hullB.py upper; $PY assemble.py
(it6_hullX.py skips h = 2, 3 at the default cut and merges the values of the first run, see LOG I6.)
