# A3 CERTIFICATE - sigma* = sup Re rho over zeros of the Leech Epstein zeta function

Tiers: [C] proved here, [L] cited, [B] certified computation (Arb 256 bit, python-flint 0.9.0, `python -I`, `taskset -c 2,3`, explicit tails), [X] floating point.

## Result

    sigma_low = 12.926341700473371443327716103128143   (Krawczyk existence, [B], A3_NTAU = 300000)
    sigma_up  = 12.926341700473371443327716103128569   (exclusion, [B])
    width     = 4.26e-31   (start 0.7256; previous version 1.001e-27, see "Corrections" below and LOG.md I11-I12)

So sigma* = sup Re rho lies in [sigma_low, sigma_up]. The bracket is a window around the root sigma_0 of
h(sigma) = A(sigma) - M(sigma), i.e. of g_2(-2^-sigma) prod_{p>=3} g_p(p^-sigma) = 1 (the "all phases extremal" point:
z_2 = -1, z_p = +1 for p >= 3). It lies inside the F6 float heuristic (12.9, 13.0).
Novelty status: the reduction to Bohr's torus and Hurwitz are standard. The identification of the extremal torus point and the 30-digit bracket are computed here; I did not search the literature for an identical earlier computation (not verified).

## 0. Normalisation
a(n) = c (sigma_11(n) - tau(n)), c = 65520/691 (matches F1/leech_zeta.py: a(2)=196560, a(3)=16773120). For Re s > 12,
Z(s) = sum_{n>=2} a(n) n^-s = c (zeta(s) zeta(s-11) - L(Delta,s)) [C], since sum sigma_11(n) n^-s = zeta(s)zeta(s-11) and a(1)=0.
Both zeta(s), zeta(s-11) have absolutely convergent Euler products for Re s > 12, hence are nonzero. Therefore
**Z(s) = c zeta(s)zeta(s-11) (1 - G(s)); Z(s)=0 <=> G(s)=1**, G = L(Delta,s)/(zeta(s)zeta(s-11)). [C]

## 1. Euler product and logarithm
[L] Mordell/Hecke: L(Delta,s) = prod_p (1 - tau(p)p^-s + p^{11-2s})^-1. [L] Deligne: tau(p) = alpha + beta, alpha beta = p^11, |alpha| = |beta| = p^{11/2}, beta = conj(alpha); absolute convergence for Re s > 13/2.
With x = p^-s: G = prod_p g_p(p^-s), g_p(x) = (1-x)(1-p^11 x)/((1-alpha x)(1-beta x)) = (1-x)(1-p^11 x)/(1 - tau(p)x + p^11 x^2). [C]
For |x| < p^-11 let l_p(x) = -sum_{k>=1} c_{p,k} x^k, c_{p,k} = (1 + p^{11k} - alpha^k - beta^k)/k; this is the analytic logarithm of g_p (sum of four log series; nearest singularities x = p^-11 and |x| = p^-5.5). [C]
**c_{p,k} >= (p^{11k/2} - 1)^2/k > 0** because alpha^k + beta^k <= 2 p^{11k/2}. [C]
Let m_p(sigma) = -log g_p(p^-sigma) = sum_k c_{p,k} p^{-k sigma} > 0. For sigma > 12, sum_p m_p(sigma) < infinity (c_{p,1} <= 1 + p^11 + 2p^{5.5}, sum_p p^{11-sigma} < infinity, higher k geometric). [C]
Hence for z in T^infinity, Lambda_sigma(z) = sum_p l_p(p^-sigma z_p) converges absolutely and uniformly, |Lambda| <= sum_p m_p, and G_sigma(z) := prod_p g_p(p^-sigma z_p) = exp(Lambda_sigma(z)) is continuous on T^infinity (product topology); G(sigma+it) = G_sigma((p^-it)_p). [C]

## 2. Theorem R (reduction)
(a) [C] If 1 is not in G_sigma(T^infinity) for every sigma >= s1 > 12, Z has no zero with Re s >= s1.
Proof: a zero sigma+it gives G = G_sigma((p^-it)) = 1, a point of G_sigma(T^infinity). The statement is pointwise in sigma, so no uniformity issue arises; the closure/density statement is not needed in this direction.
(b) [C + L] If sigma_0 > 12 and G_{sigma_0}(z) = 1 for some z in T^infinity, then for every r > 0, Z has a zero with |Re rho - sigma_0| < r; hence sigma* >= sigma_0.
Proof. Kronecker [L], continuous k-dimensional form (Hardy-Wright, Ch. XXIII, "Kronecker's theorem, continuous variable", Thm 444 in the editions I know; theorem number not re-checked here; NOT the one-variable Thm 442): if lambda_1..lambda_k are Q-linearly independent reals and alpha_1..alpha_k are arbitrary, then for every T, eps > 0 there are t > T and integers q_j with |t lambda_j - q_j - alpha_j| < eps. Apply with lambda_j = log p_j / (2 pi) (Q-linearly independent by unique factorisation). Passage to T^infinity [C]: write z_p = e^{-i a_p}. For each n choose P_n increasing to infinity and, by the theorem with k = pi(P_n), a real t_n with |p^{-i t_n} - z_p| < 1/n for all p <= P_n. Then (p^{-i t_n})_p -> z in the product topology, and the tails p > P_n are controlled uniformly by the m_p bound below, so no density in the whole of T^infinity is needed beyond this sequence. Let D = {|w - sigma_0| <= r}, r < sigma_0 - 12. Put f_n(w) = G(w + i t_n) - 1, f(w) = exp(Lambda_w(z)) - 1 (analytic in w).
On D the tails sum_{p>P} m_p(Re w) <= sum_{p>P} m_p(sigma_0 - r) -> 0 uniformly, and each factor is continuous in z_p, so f_n -> f uniformly on D; f(sigma_0) = 0.
f is not identically 0. Otherwise Lambda_w(z) (values in 2 pi i Z, continuous) is constant on D, hence on Re w > 12 by analytic continuation, and tends to 0 as Re w -> infinity, so it is 0. But 2^w Lambda_w(z) -> -c_{2,1} z_2 = -2073 z_2 != 0 (the k >= 2 terms of p=2 and all p >= 3 are o(2^-w): 2^w sum_{p>=3} m_p(w) is non-increasing and tends to 0). Contradiction.
So sigma_0 is an isolated zero of f; pick r' <= r with no zero of f on |w - sigma_0| = r'. Hurwitz: for large n, f_n has a zero w_n in |w - sigma_0| < r'; then G(w_n + i t_n) = 1, so Z(w_n + i t_n) = 0, with real part within r' of sigma_0. QED

## 3. Exclusion (upper bound)
Notation: y = 2^-sigma, l_2(sigma,theta) = l_2(y e^{i theta}), A(sigma) = l_2(sigma, pi) (real, > 0), M(sigma) = sum_{p>=3} m_p(sigma), h = A - M.
**Lemma E** [C + B]. Let sigma >= 12.8. If G_sigma(z) = 1 then |l_2(sigma, theta_2)| <= M(sigma).
Proof. Lambda(z) = 2 pi i k. |Lambda| <= m_2 + M < 2 pi ([B] at sigma = 12.8: m_2 + M = 0.6358, dominance_check_output.txt; both decrease in sigma since all c_{p,k} > 0), so k = 0, l_2 = -sum_{p>=3} l_p, |l_2| <= M. QED
**Lemma P2** [C + B]. For sigma >= 12.8 and all theta, |l_2(sigma,theta)| >= A(sigma).
Proof. a_k = (-1)^k c_k y^k (c_k = c_{2,k}), theta = pi + phi, l_2 = -sum a_k e^{ik phi}, f(phi) = |l_2|^2 = sum_{j,k} a_j a_k cos((k-j)phi), so
f(phi) - f(0) = 4 sum_{j<k} (-1)^{j+k+1} c_j c_k y^{j+k} sin^2((k-j) phi/2).
Terms with k-j odd are >= 0; keep only (1,2): 4 c_1 c_2 y^3 sin^2(phi/2). For even d = k-j use sin^2(d u) <= d^2 sin^2 u. So f(phi) - f(0) >= 4 y^3 sin^2(phi/2) B(y),
B(y) = c_1 c_2 - sum_{j<k, k-j even >= 2} (k-j)^2 c_j c_k y^{j+k-3}. B is non-increasing in y (positive coefficients, non-negative powers), so B(y_max) > 0 gives every sigma >= sigma_max.
Truncation at K = 60: pairs with k > K contribute at most m_2 sum_{k>K} k rho^k <= m_2 (K+1) rho^{K+1}/(1-rho)^2, using c_k y^k <= rho^k/k with rho = (1 + 2^11 + 2*2^{5.5}) y < 1 (k c_k <= 1 + 2^{11k} + 2*2^{5.5k} <= (1+2^11+2*2^{5.5})^k), and sum_{k>=K+1} k rho^k = rho^{K+1}((K+1)/(1-rho) + rho/(1-rho)^2) <= (K+1) rho^{K+1}/(1-rho)^2. [B] lemma_min_pi.py: B >= 1.3e8 > 0 at sigma = 12.8. Then f(phi) >= f(0) = A^2. QED
**Corollary X** [C]. If sigma >= 12.8 and A(sigma) > M(sigma), then 1 is not in G_sigma(T^infinity): no zero of Z on Re s = sigma.
**Monotonicity.** M is non-increasing in sigma. So if S is the Arb enclosure of A over [a,b] and S > upper(M(a)), then h > 0 on [a,b]. [B] upper_bound.py `lemma`, adaptive boxes.
**Computing M** [B]: M(sigma) = -log(G(sigma)/g_2(2^-sigma)), G(sigma) = L(Delta,sigma)/(zeta(sigma)zeta(sigma-11)), no prime truncation. L(Delta,sigma) is summed to N = 300000 with exact integer tau(n) (from prod(1-q^n)^24 via Jacobi's cube identity; asserts tau(1..5), tau(11), tau(23)), tail |tau(n)| <= d(n) n^{11/2} <= 2 n^6 [L Deligne; d(n) <= 2 sqrt n], sum_{n>N} 2 n^{6-sigma} <= 2 N^{7-sigma}/(sigma-7).
**Range to infinity** [B + C] (tail_infinity.py). For sigma >= 13.412: (2 c_1 y - m_2(y))/y = c_1 - sum_{k>=2} c_{2,k} y^{k-1} is non-decreasing in sigma; 2^sigma M(sigma) is non-increasing; A(sigma) >= c_1 y - sum_{k>=2} c_k y^k = 2 c_1 y - m_2(y). Checked: 2 c_1 y0 - m_2(y0) = 0.16994 > M(13.412) = 0.11238 at y0 = 2^-13.412. Hence A > M for all sigma >= 13.412, with no cited dominance theorem. (A crude Deligne-type absolute-value dominance bound I tried first fails numerically, 196889 > 196560; it is not used.)
**Result** [B] (upper_lemma_output.txt, 147 sigma-boxes, N = 300000): h < 0 at s_neg = 12.92634170047337144332771610312760299617, h > 0 at s_pos = 12.92634170047337144332771610312856856191, and h > 0 on [s_pos, 13.412]. With the infinity range and Corollary X: **Z has no zero with Re s >= s_pos**; sigma_up = s_pos.

## 4. Existence (lower bound)
Take z = (e^{i theta_2}, e^{i theta_3}, 1, 1, ...) (rule R1: z_p = 1 for p >= 5; since Re l_p(p^-sigma z) >= -m_p with equality at z = 1, this makes the real tail as negative as possible).
Lambda_sigma(z) = l_2(sigma,theta_2) + l_3(sigma,theta_3) - M_5(sigma), M_5 = M - m_3 (enclosed through the L-quotient with the same explicit tail, so the infinite product over p >= 5 is fully accounted for). F(theta_2,theta_3) := Lambda_sigma(z) is a map R^2 -> C = R^2; F = 0 implies G_sigma(z) = 1.
Krawczyk [L] (Krawczyk 1969; Neumaier, Interval Methods for Systems of Equations, Ch. 5): for a box X, m in X, Y ~ J(m)^-1, K(X) = m - Y F(m) + (I - Y J(X))(X - m); if K(X) lies in the interior of X, F has a unique zero in X. F(m) and J(X) are evaluated in Arb with M_5 a ball, so the conclusion holds for every value of M_5 in its enclosure. [B]
Result v2 (after correction; lower_krawczyk_R1_output_v2.txt, push_above_output.txt, N = 300000): with box radii 1e-1..1e-60 (every power of ten; the first version skipped 1e-16, 1e-17 and stalled at e = 27, which I had wrongly attributed to the tail bound) Krawczyk certifies sigma = s_dec - 10^-e for all e = 2..39, with s_dec = s_neg = 12.926341700473371443327716103127603 (an Arb ball enclosing the decimal), theta_3 -> 1.886e-15, box radius 1e-16. push_above.py then certifies sigma = s_neg + j 10^-32 for j = 0..54 and fails at j = 55. Hence sigma_low = s_neg + 5.4e-31 = 12.926341700473371443327716103128143, theta_3 ~ 6.6e-16 there (r = 1e-16); sigma_up - s_neg = 9.66e-31, so the width is 4.26e-31. Failure at j = 55 is expected near the fold: the Tier X estimate of the root of h is s_neg + 6.2e-31 (from theta_3 = 2.405 sqrt(d)); the enclosure radius of M_5 (~1e-31) and the shrinking margin, not a proof of non-existence. Older output (stall at e = 27, width 1.001e-27) is kept in lower_krawczyk_R1_output.txt and runs/ as history. By Theorem R(b): sigma* >= sigma_low.
Geometry [heuristic, not used in the proofs]: at theta = (pi, 0) Re F is stationary and F = h(sigma) is real, the Jacobian is singular (a fold); solutions near the fold exist on the side h < 0 with theta ~ sqrt(-h), consistent with the numbers (theta_3 ~ 2.405 sqrt(eps)).

## 5. Controls
Corrected after verification: the old "exclusion fails at 12.7" control in upper_bound.py was hard-coded (`a < SIG_LEMMA` returned False without computing); it is replaced by the computed rows below (controls.py, controls_output.txt; tail_infinity.py is a second computed control).
| control | script | expected | observed |
|---|---|---|---|
| positive: Krawczyk at 12.6864 | lower_krawczyk.py | success | success |
| negative: Krawczyk at 13.5 | lower_krawczyk.py | fail | fail |
| positive: exclusion at 13.412 | upper_bound.py lemma, tail_infinity.py | success | success |
| negative (computed): A(12.7) vs M(12.7), direct Arb | controls.py | A < M | A = 0.272052951462032, M = 0.351844500995066, A < M certified |
| negative (computed): tail_infinity at 12.7 | tail_infinity.py | fail | 2 c1 y - m2 = 0.2514 < M = 0.3518 |
| positive: Krawczyk at s_neg - 1e-20, unperturbed | controls.py | success | success |
| negative: Krawczyk at s_neg - 1e-20, lT + 1e-18 / 1e-12 / 1e-6 (perturbed tail constant) | controls.py | fail | fail, fail, fail |
| diagnostic: same with lT - 1e-12 | controls.py | success | success |
| negative: Krawczyk at s_pos + 1e-20 / 1e-12 / 1e-6 (sigma above the exclusion point) | controls.py | fail | fail, fail, fail |
| negative: Lemma P2 at sigma <= 12.6 | lemma_min_pi.py | B < 0 | B < 0 |
| rule R2 (z_5 = -1) at 12.6864 | lower_krawczyk.py R2 | diagnostic | fails; discarded (runs/) |
| [X] grid minimum of abs(l_2) = A(pi) | lemma_min_pi.py | equal | equal to 1e-10 |
A Krawczyk failure is not a proof of non-existence; the controls show only that the test is not vacuous.

## 6. Limits
* Relies on [L]: Deligne's bound, Hecke Euler product, Kronecker, Krawczyk, Hurwitz; and on python-flint 0.9.0. Proofs are written for human checking. No independent verifier has re-run or refuted them.
* Claimed: sigma* in [sigma_low, sigma_up], width 4.26e-31 (A3_NTAU = 300000; the exclusion side still has the 9.66e-31 sign gap of h; the Tier X root estimate lies at s_neg + 6.2e-31 inside the bracket). Not claimed: that sigma* equals the root of h exactly (the sandwich implies it to 30 digits only), nor whether sigma* is attained by a zero or only approached.
* Not verified: whether this value appears in the literature.
* Files: common.py (default A3_NTAU = 300000), controls.py, push_above.py, lower_krawczyk.py (default A3_SNEG = s_neg above), lemma_min_pi.py, upper_bound.py (tri / cover / lemma), lower_krawczyk.py, tail_infinity.py, dominance_check.py, *_output.txt, json, runs/ (N = 6000 and 60000 runs), LOG.md. The tri/cover outputs are from N = 6000 and are history only.

## Reproduce (defaults: A3_NTAU = 300000, A3_SNEG = 12.926341700473371443327716103127603; Arb 256 bit)
    PY="taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I"
    $PY upper_bound.py lemma          # ~815 s: s_neg, s_pos, 147 boxes (runs/upper_lemma_N300000.txt)
    $PY tail_infinity.py
    $PY lower_krawczyk.py R1          # ~95 s: e = 2..39, writes lower_krawczyk_R1_v2.json
    $PY push_above.py R1              # ~4 min: j = 0..54 certified, j = 55 fails
    $PY controls.py R1                # ~25 s
Environment overrides A3_NTAU, A3_SNEG, A3_EMAX are optional; the old N = 6000 default was changed.

## Corrections after independent verification (2026-12-14)
* Old width 1.001e-27 was sound but not optimal: the Krawczyk radius list skipped 1e-16/1e-17; the stated reason (tail bound) was wrong. Fixed, width now 4.26e-31.
* h-sign gaps in LOG I6/I8 were quoted 1000x too large (2.47e-28, 9.66e-31 are right).
* The 12.7 exclusion control was hard-coded; replaced by computed controls (section 5).
* Kronecker citation corrected to the continuous k-dimensional theorem, with the passage to T^infinity (section 2(b)).
