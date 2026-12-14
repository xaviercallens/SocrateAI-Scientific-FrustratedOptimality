# F9 frontier: ranked hypotheses (preregistration of the quick tests)

Written 2026-12-14, after the three literature sweeps (LIT_numbertheory.md, LIT_optimality.md, LIT_analogies.md) and
BEFORE any F9 test. Rules of PREREG.md apply. Tiers: [C] proved here, [L] cited with exact statement, [B] certified
(Arb: `taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I`), [X] floating point.

Disclosure. No code was run while writing this file. Every number marked "hand" below is a pencil estimate made to
check that a hypothesis is not empty; it is Tier X at best and is NOT a result. Items marked "from memory" were not
checked against a source and the test must re-derive or re-check them first.
Budget per tested hypothesis: at most 12 iterations and about 45 min CPU on cores 2,3. One metric each. Kill criteria
are fixed here and are not loosened afterwards. The first four are tested; each has its own directory and shares no
file with the others (code from F8 is copied, not imported).

Notation. Paper variable: Z_L(s) = sum_{n>=1} a_L(n) n^-s with a_L(n) = number of vectors of norm 2n (even lattices);
abscissa d/2; sigma*(L) = sup Re rho; phi(L) = sigma*(L) - d/2. This phi is sigma_L of Stroembergsson-Soedergren
(arXiv:1305.1333) shifted by the abscissa, and sigma(Q) of Bombieri-Mueller (2008, not read); the reduction to the Bohr
torus is the Bombieri-Mueller / Bombieri-Ghosh / Righetti method (sweep A). None of the hypotheses claims that
quantity or that method as new.

Ranking (novelty x feasibility):

| rank | id | short title | kind | N | F | NxF | seed |
|---|---|---|---|---|---|---|---|
| 1 | H1 | Leech is the unique maximiser of phi in its genus; Niemeier spectrum | theorem | 7 | 8 | 56 | S2 + S3 |
| 2 | H2 | A third lattice phase for a completely monotone potential in d = 3 | theorem (certified) | 6 | 9 | 54 | S3 (scale side), new |
| 3 | H3 | Zeta-tail universality: phi of rootless/extremal lattices and the 1-points of zeta | conjecture with evidence + certified | 7 | 7 | 49 | S5 |
| 4 | H4 | Universal optimality on Narain moduli space (c = 2, 3) | conjecture with evidence | 8 | 6 | 48 | analogy (sweep C) |
| 5 | H5 | Certified F(mcc), local minimality, duality gap of Phi_3 | certified computation | 5 | 9 | 45 | F8-A2 follow-up |
| 6 | H6 | Cubic lattices: phi(Z^d) <= 0 iff d in {1,2,4,8}; one-class genus is not enough | theorem (partial) | 6 | 6 | 36 | S1 replaced |
| 7 | H7 | Code/lattice mirror: Type II length-24 pencil | certified computation | 5 | 7 | 35 | S4 replaced |
| 8 | H8 | Lean: reflection lemma and self-dual minimax for abstract scale families | formalisation | 3 | 5 | 15 | paper problem |

---------------------------------------------------------------------------------------------------------------------

## H1 (rank 1). Leech maximises arithmetic frustration in the genus II_24; the Niemeier spectrum
Directory: `H1_niemeier/`. Kind: theorem (with certified constants).

Setting [C, to be re-derived in the test]. A Niemeier lattice with Coxeter number h (24h roots, h = 0 for Leech) has
theta = E_12 + kappa Delta with kappa = 24h - 65520/691, hence
Z_L(s) = (65520/691) zeta(s) zeta(s-11) (1 + c(h) G(s)), G = L(Delta,s)/(zeta(s)zeta(s-11)),
c(h) = (691*24h - 65520)/65520. Zeros in Re s > 12: G(s) = -1/c(h), i.e. Lambda := log G = w_k with
w_k = log(1/|c|) + i pi (2k) if c < 0, and log(1/c) + i pi (2k+1) if c > 0. c(0) = -1 (target 0), c(2) = -0.4938,
c(3) = -0.2407, c(h) > 0 for h >= 4 (arithmetic only). List of Coxeter numbers of the 23 root lattices: from memory,
to be tabulated from a source in the test (20 distinct values of h expected, including 0).

Statement.
(a) [theorem] For every Niemeier lattice L with roots, sigma*(L) < 12.8 < sigma*(Leech) = 12.92634...; so the Leech
    lattice is the unique maximiser of phi among the 24 Niemeier lattices. Mechanism: |Lambda_sigma(z)| <= sum_p m_p(sigma)
    on the whole torus (F8-A3 notation), which is 0.6358 at sigma = 12.8 [B in F8, to be recomputed], while every root
    lattice has a target with |w| >= min(log(1/0.4938), pi) = 0.7057 (hand). Only the target w = 0 (no roots) is
    governed by the hole of the image of the torus, every other target by its outer rim.
(b) [theorem + B] For h = 2, 3 (-1 < c < 0): sigma*(L) is the unique root sigma_0 > 12 of
    zeta(s) zeta(s-11) L(Delta x lambda, s) / (zeta(2s) zeta(2s-22)) = 1/|c(h)|, lambda = Liouville function (this is
    prod_p g_p(-p^-s), the torus point z_p = -1 for all p). Hand estimates: about 12.6 (h = 2) and 12.2 (h = 3).
(c) [conjecture, B where reached] For h >= 4, sigma*(h) is the root of the support-function equation
    min_phi [ H_sigma(phi) - Re(e^{-i phi} w_0) ] = 0, H_sigma(phi) = sum_p max_theta Re(e^{-i phi} l_p(p^-sigma e^{i theta}));
    all these values are below 12.1 (hand); the least frustrated Niemeier lattice is h = 4 (A_3^8); among h >= 4 the
    largest sigma* is at h in {8, 9, 10}. sigma* is therefore NOT monotone in |c(h)| and D_24 is NOT the most frustrated
    (this contradicts the prediction H-1 of sweep A; both predictions are on record).
(d) [corollary, bridge S3 inside one genus] theta_L(alpha) - theta_Leech(alpha) = 24h Delta(i alpha) > 0 for all alpha,
    so inside II_24 the scale regret is increasing in h at every scale while phi is maximal at h = 0: in this genus the
    scale-optimal lattice is the arithmetically most frustrated one.

Why it matters. First statement relating the two indices of the paper on a natural finite family; first sigma* values
for rational lattices of rank > 2 other than Leech (gap G-1, G-4 of sweep A); explains the Leech value as a "hole"
phenomenon caused by rootlessness, which is exactly what scale optimality demands.

Metric (one): number of Niemeier lattices (out of 24) whose sigma* is certified [B] strictly below sigma_low(Leech) =
12.926341700473371443327716103128143. Secondary outputs (not the metric): certified brackets for h = 2, 3; Tier X
table for h >= 4.

Quick test. it1 re-derive c(h), tabulate h; it2 recompute sum_p m_p(12.8) in Arb (copy of F8 common.py); it3 check
|w| > bound for all 23; it4-6 closed form (b): Arb root bracket, per-prime lemma "max_theta Re l_p is at theta = pi"
for sigma >= 12.15 (finite primes in Arb + tail); it7-10 Tier X support function for h >= 4; it11-12 controls
(h = 0 must NOT be excluded by the argument; a fictitious c = -0.99 must give a large sigma*, see remark).

Kill (fixed). (a) is killed if for some h >= 2 a zero is certified with Re s >= 12.8, or if the recomputed bound
sum_p m_p(12.8) is not below 0.7057. (b) is killed if the per-prime lemma fails in Arb for some prime at the bracket.
(c) is recorded as falsified if the Tier X ordering differs from the stated one (min at h = 4; max among h >= 4 in
{8, 9, 10}).

Remark (not a claim for lattices). On the pencil E_12 + kappa Delta, sigma*(c) -> infinity as c -> -1 while
sigma*(-1) = 12.926: sigma* is discontinuous at the rootless point (consistent with lower semicontinuity in
arXiv:1305.1333), and for c near -1 there is a zero-free strip inside (12, sigma*) (compare Righetti, arXiv:1506.05716,
Thm 1.1). No integral lattice of rank 24 or 32 sits in that window (hand check of a(1) values).

Prior art and threat. Method: Bombieri-Mueller, Bombieri-Ghosh (both NOT read), Righetti (read). Not found in sweep A:
any sigma* for rank > 2, any statement across a genus. Threat MEDIUM: a referee may call (a) a first-term argument;
the answer is (b)-(d) and the certified values. Heimendahl et al. (arXiv:2105.07868, read in part) give the theta
formula used.

---------------------------------------------------------------------------------------------------------------------

## H2 (rank 2). A third lattice phase for a completely monotone potential in dimension 3
Directory: `H2_third_phase/`. Kind: theorem by certified computation, plus a conjecture.

Setting. Covolume-one lattices in R^3. For a > 1 let f_a(r^2) = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2 / a}, a positive
mixture of two Gaussians whose scales lie on both sides of the FCC/BCC transition alpha = 1. Its lattice energy is,
by Poisson, T_a(L) = theta_L(a) + theta_{L*}(a) (up to the constant term); T_a(L) = T_a(L*).
m.c.c. = body-centred tetragonal lattice with c/a = 2^{1/4} (from memory: Conway-Sloane; hand check: its minimal norm
at covolume one is (1+sqrt 2)/2 = 1.2071 with 8 minimal vectors, against 1.1906 for BCC and 1.2599 for FCC).

Statement.
(a) [C, symmetry] m.c.c. is a critical point of T_a on the space of covolume-one lattices for every a > 0: the
    tetragonal point group leaves a one-dimensional space of invariant tangent directions (the Bain path
    BCC - m.c.c. - FCC), duality reverses that path about m.c.c., and T_a is duality invariant.
(b) [B] There is a_1 in [8, 30] with T_{a_1}(mcc) < T_{a_1}(FCC) = T_{a_1}(BCC). Hence for the completely monotone
    potential f_{a_1} neither FCC nor BCC is a ground state among lattices of covolume one. Hand estimate of the
    crossover: a_c about 10.8; for a = a* = 1.327 and a = 3, 6 FCC/BCC are lower (hand).
(c) [conjecture, X] For a > a_c the m.c.c. lattice is the ground state of T_a among lattices (strict local minimum
    with positive definite Hessian; global by multi-start), and for 1 < a < a_c the ground states are exactly FCC and
    BCC; at a_c there is a triple point FCC / BCC / m.c.c.

Why it matters. Luo-Wei (arXiv:2609.17356, p. 47 as read by sweep C) state that their argument gives no conclusion
for Gaussian mixtures whose support crosses the transition. (b) answers that case in the negative with an explicit
completely monotone potential, and makes the m.c.c. lattice (the conjectured minimiser of Phi_3) a ground state of a
potential energy, i.e. it identifies the "least favourable potential" side of the minimax in Phi_3. It needs the
dual-scale framework (reflection + self-dual point) to be stated at all.

Metric (one): certified sign margin of D(a) = theta_FCC(a) + theta_BCC(a) - 2 theta_mcc(a) at the best a found,
as (lower bound of D)/(theta_FCC(a) - 1), with Arb radius.

Quick test. it1 Gram matrices, exact check of covolume, minimal vectors, isoduality of BCT(2^{1/4}) and of the Bain
path duality; it2 Tier X scan of D(a), a in [1, 30], locate a_c; it3 Arb theta with explicit tail bound, certify
D(a_1) > 0 and D(a*) < 0 (negative control: the sign must flip); it4 Arb root bracket for a_c; it5-6 gradient (must
vanish, control of (a)) and Tier X Hessian of T_a at m.c.c. for a on both sides of a_c; it7-10 Tier X multi-start
minimisation of T_a over the 5-dimensional shape space at 6 values of a; it11-12 controls: single Gaussian (a mixture
with one weight set to 0) must return FCC for a > 1 as in Luo-Wei.

Kill (fixed). Killed if D(a) <= 0 for every a in [1, 30] (Tier X scan on a grid of step 0.05, confirmed in Arb at the
grid maximum). (c) is recorded as falsified if the multi-start finds a lattice below m.c.c. by more than 1e-9 relative
in T_a - 2 at some a > a_c, or if the Hessian at m.c.c. is not positive definite there; (b) would stand.

Prior art and threat. Luo-Wei 2026 (FCC/BCC for single Gaussians and one-sided mixtures; "m.c.c. is the geometric mean
of fcc and bcc"), Conway-Sloane (m.c.c. optimal among isodual lattices for packing, covering, quantising), Betermin
2021 ("no universal minimizer in d = 3"). Not found in sweeps B and C: any lattice ground state other than FCC/BCC
for a completely monotone potential in d = 3, or any theta statement about m.c.c. Not searched: the physics
literature on two-scale Gaussian-core mixtures. Threat MEDIUM: (b) is a short computation once stated; the crossover
is at large a where both theta - 1 are tiny (relative gain is large, absolute gain is not): this must be said.

---------------------------------------------------------------------------------------------------------------------

## H3 (rank 3). Zeta-tail universality: bounded phi for arithmetic lattices, and the 1-points of zeta
Directory: `H3_zeta_tail/`. Kind: certified computation (ranks 32, 40) + conjecture with evidence (ranks 48, 72).

Setting. For k = 12, 16, 20 the cusp space S_k(SL_2(Z)) is one-dimensional (Delta_k), so EVERY rootless even
unimodular lattice of rank 2k has Z_L = c_k (zeta(s) zeta(s-k+1) - L(Delta_k, s)), c_k = -2k/B_k. Put u = s - (k-1).

Statement.
(a) [B + C] For k = 16 and k = 20, sigma*(L) = k - 1 + u_k for every rootless even unimodular lattice of rank 32,
    resp. 40, where k - 1 + u_k is the root of the F8-A3 equation at the torus point z_2 = -1, z_p = +1 (p >= 3);
    u_12 = 1.92634170047... is the F8 value.
(b) [C + B] u_k -> u_inf as k -> infinity, where u_inf is the unique root > 1 of zeta(u) (2^u - 1) = 2^u + 1
    (hand: about 1.940), and u_inf = sup{Re s : zeta(s) = 1}; |u_k - u_inf| decreases at least geometrically
    (hand: u_inf - u_12 about 0.014). So phi = u_k - 1 stays bounded (about 0.93-0.94) in ranks 24, 32, 40.
(c) [conjecture, X] For an extremal even unimodular lattice of rank 24m (minimal norm 2m+2), phi = v_{m+1} - 1 + small,
    where v_j = sup Re of the zeros of the tail sum_{n >= j} n^-u (v_2 = u_inf). Hand: v_3 about 2.5 (root of
    log(1 + 3^-v) = -log(1 - 4^-v) - sum_{p >= 5} log(1 - p^-v)), hence sigma*(P_48) about 25.5, phi about 1.5.
    Consequence: (sigma* - n/2)/n is NOT decreasing along extremal lattices (0.0386 at n = 24, about 0.031 at 48),
    it stays of order 1/24, far below the median of the random-lattice law of arXiv:1305.1333 (Thm 1, Thm 3).

Why it matters. Answers seed S5 with a mechanism: for arithmetic lattices the Eisenstein part makes the Epstein zeta
a perturbation of a tail of the Riemann zeta function, so phi is governed by the first shell index, not by the rank;
random lattices have phi of order n. It also explains the F8 constant 0.92634 as a perturbation of a universal one.

Metric (one): |u_16 - u_inf| / |u_12 - u_inf| with certified enclosures of the three numbers (prediction: < 1).

Quick test. it1 tau_16, tau_20 coefficients (Delta E_4, Delta E_8; exact integers, asserts on first values);
it2-4 port of the A3 exclusion and existence steps for k = 16 (analogue of Lemma P2 must be re-proved in Arb, it is
not assumed); it5 k = 20; it6 u_inf in Arb with the same two-sided argument for zeta(s) - 1; it7 the ratio;
it8-10 extremal theta series of ranks 48, 72 in exact arithmetic, dominant-term abscissa and Tier X torus
optimisation for sigma*; it11-12 controls: k = 12 must reproduce F8 to 20 digits; E_8 (k = 4, no cusp form) must give
no solution.

Kill (fixed). (a) killed for a given k if the Lemma P2 analogue fails in Arb at the bracket (then the extremal point is
not the antipodal one). (b) killed if the ratio is >= 1 or if u_16, u_20 are not both between u_12 and u_inf + 1e-3.
(c) killed if the Tier X sigma*(P_48) - 23 differs from the Tier X v_3 by more than 0.1.

Prior art and threat. arXiv:1305.1333 (random lattices; rational case called "not an easy task"). The constant
u_inf as the right-most abscissa of the 1-points of zeta is very probably in the literature (from memory a value
1.9401... exists; source not identified, NOT verified) - no novelty is claimed for u_inf, only for the link with
Epstein zeta functions of rank 24, 32, 40. Conrey-Ghosh 1994 (abstract only) is relevant to rank 48. Threat MEDIUM.

---------------------------------------------------------------------------------------------------------------------

## H4 (rank 4). Universal optimality on Narain moduli space
Directory: `H4_narain/`. Kind: conjecture with evidence (transfer from the modular bootstrap).

Setting. A Narain lattice of central charge c is the Euclidean lattice Z^{2c} with Gram matrix
M(G,B) = [[G^-1, -G^-1 B],[B G^-1, G - B G^-1 B]], G symmetric positive definite, B antisymmetric (c x c); the spinless
torus partition function at tau = i beta is theta_M(beta) up to the eta factor. M^-1 is conjugate to M, so every
Narain lattice is isodual [C, one line; to be re-checked in the test] and theta_M(beta) = beta^-c theta_M(1/beta).
Narain frustration index: Phi^N_c = inf over (G,B) of sup_beta log(theta_M(beta)/m^N_beta), m^N_beta the minimum over
the Narain family.

Statement.
(a) [C] On a family of isodual lattices the dual-scale obstruction of the paper is empty, and only beta >= 1 matters.
(b) [conjecture] Phi^N_2 = 0, attained exactly at the SU(3)_1 point Lambda(A_2): it minimises theta_M(beta) over
    the c = 2 Narain moduli for EVERY beta > 0. Same for c = 3 with Lambda(A_3).
(c) [L] Phi^N_1 = 0 (square lattice in the radius family; classical, source to be cited in the test), Phi^N_4 = 0
    (E_8 is Narain: Chu-Jung arXiv:2610.22633, Section 5; universally optimal: CKMRV), and the Leech lattice is not
    Narain (Chu-Jung), so c = 12 is the first place where the unrestricted optimum is excluded.

Why it matters. Moves the index from lattices to a physical moduli space; Chu-Jung prove only the beta -> infinity
corner (spectral gap). A positive answer is a "universal optimality" statement for free-boson CFTs; a negative answer
(some beta where another point wins) would be the first frustrated family with no dual-packing obstruction.

Metric (one): max over beta in {1, 1.25, 1.5, 2, 3, 4, 6} of [theta_{Lambda(A_2)}(beta) - min_{multi-start} theta_M(beta)]
/ (theta_{Lambda(A_2)}(beta) - 1), Tier X (prediction: 0 within 1e-10).

Quick test. it1 build M(G,B), verify isoduality and theta reflection numerically, identify Lambda(A_2) (must have
minimal norm 4/3, Chu-Jung Thm 1); it2 gradient at Lambda(A_2) for 7 values of beta (must vanish); it3 Hessian
eigenvalues there; it4-7 multi-start (200 starts) minimisation over (G,B) (4 parameters) per beta; it8 Arb
certification of the Hessian signs at beta = 1 and 2; it9-11 same Tier X protocol for c = 3 (9 parameters) at
3 values of beta; it12 control: restricted to B = 0 and G = r^2 I the minimiser must be r = 1.

Kill (fixed). (b) is killed for c = 2 if a Narain point has theta_M(beta) below Lambda(A_2) by more than 1e-9 relative
(in theta - 1) at any tested beta, reproduced from two different starts; or if the Hessian at Lambda(A_2) has a
negative eigenvalue at some tested beta. A kill is itself reportable (Phi^N_2 > 0, Tier X).

Prior art and threat. Chu-Jung (read), arXiv:2612.03720 (abstract), Hartman-Mazac-Rastelli and Afkhami-Jeddi et al.
(bootstrap/LP dictionary). NOT read: the string-theory literature on extrema of the one-loop vacuum energy at
enhanced-symmetry points (Ginsparg-Vafa 1987, from memory), Luo-Wei "On ratios of theta functions"
(arXiv:2605.07580, abstract only, motivated by Narain averages). Threat MEDIUM-HIGH that the c = 2 statement, or its
local version, is known in physics; it must be searched before any claim.

---------------------------------------------------------------------------------------------------------------------

## H5 (rank 5). Certified F(mcc), local minimality, and the duality gap of Phi_3
Directory: `H5_phi3_sandwich/`. Kind: certified computation. (Not in the tested four; about 10 min of Arb for (a).)

Statement.
(a) [B, conditional on L = Luo-Wei arXiv:2609.17356 Thm 1.1, unrefereed] Phi_3 <= F(mcc) =
    max_{alpha >= 1} log(theta_mcc(alpha)/theta_FCC(alpha)), enclosure of width <= 1e-12 near 6.845e-4, unique
    non-degenerate maximiser near alpha* = 1.327.
(b) [C] The first-order minimax (Danskin) condition at m.c.c. holds automatically by the symmetry argument of H2(a);
    so the test proposed in sweep C (stationarity residual) cannot fail and is dropped.
(c) [B] Second-order condition: the gradient g of r_L(alpha*) at m.c.c. is non-zero (a kink along the Bain path) and
    the Hessian of (1/2)(r_L(alpha*) + r_{L*}(alpha*)), corrected for the motion of the maximiser, is positive
    definite on the 4-dimensional complement of g: m.c.c. is a strict local minimiser of F.
(d) [X] Two-point weak dual: D_2 = sup_a inf_L (1/2)(R_L(a) + R_{L*}(a)), R = theta/m - 1, is about 4.5e-4 (hand),
    attained with FCC/BCC as ground states, so D_2 < F(mcc): strong duality fails at the two-point level and m.c.c. is
    not the ground state of the least favourable two-point potential at scale alpha*.
Metric (one): width of the Arb enclosure of F(mcc).
Kill (fixed): no unique interior maximum on alpha >= 1, or enclosure not containing a value within 1e-6 of 6.845e-4;
(c) killed, and with it the local form of Conjecture "mcc" of the paper, if an eigenvalue is certified negative.
Prior art and threat: Luo-Wei, Qiu et al., Muratov-Novaga (box-cover certificates); an application of known technique;
value and minimax role of m.c.c. not found in sweeps B, C.

## H6 (rank 6). Cubic lattices and the eigenform criterion beyond level one (seed S1 replaced)
Directory: `H6_cubic/`. Kind: theorem for even d (partial), conjecture for odd d.

Statement. The Epstein zeta function of Z^d has no zero in Re s > d/2 if and only if d in {1, 2, 4, 8}.
(a) [C + L] d = 1, 2, 4, 8: Euler products up to an elementary factor (2 zeta(2s); 4 zeta L(chi_4);
    8 (1 - 4^{1-s}) zeta(s) zeta(s-1); 16 (1 - 2^{1-s} + 2^{4-2s}) zeta(s) zeta(s-3)) - formulas from memory, to be
    re-derived.
(b) [C + B] d = 6: Z = 16 zeta(s-2) L(s,chi_4) - 4 zeta(s) L(s-2,chi_4) is a difference of two Euler products;
    the torus ratio is unbounded as sigma -> 3+, so zeros exist with Re s > 3 although the genus of Z^6 has one
    class and theta is purely Eisenstein. So "one-class genus implies phi <= 0" (first half of sweep A's H-5) is
    false; the right criterion is "theta_L is a Hecke eigenform away from the level".
(c) [conjecture, X/B] d = 3, 5, 7 and all d >= 9: zeros with Re s > d/2.
Metric (one): number of d in {3, 5, 6, 7, 10, 12} with a zero certified by an Arb winding number in Re s > d/2.
Kill (fixed): (b) killed if the sup over the torus of the ratio stays below the target for all sigma > 3 (Arb);
the "iff" is killed if for some d outside {1,2,4,8} a zero-free half-plane Re s > d/2 is proved.
Prior art and threat: multiplicativity of r_d(n)/2d exactly for d = 1, 2, 4, 8 is classical (from memory, source not
identified); Travenec-Samaj arXiv:1909.07112, 2110.09368 and McPhedran et al. arXiv:1601.01724 on off-critical zeros
of hypercubic Epstein zeta functions were NOT read. Threat HIGH: read them first.

## H7 (rank 7). Code/lattice mirror on the Type II length-24 pencil (seed S4 replaced)
Directory: `H7_code_mirror/`. Kind: certified computation (exact arithmetic).

Statement. Type II binary codes of length 24 have W = W_Golay + A_4 x^4 y^4 (x^4 - y^4)^4 (Gleason; from memory, to
be re-derived), A_4 in {0, 6, 12, 18, 24, 30, 42, 66} for the nine codes (from memory).
(a) [C] W(1,t) is increasing in A_4 for every t in (0,1): the Golay code is scale-optimal in its class, as Leech is in
    II_24.
(b) [B] The Duursma root displacement delta(A_4) = max_roots | |T| - 2^{-1/2} | is 0 at A_4 = 0 and positive and
    non-decreasing on the other seven values.
Mirror: on codes the scale-optimal object satisfies the Riemann hypothesis analogue and the others do not; on
lattices (H1) the scale-optimal object is the most frustrated. The difference is Duursma's normalisation (division by
MDS enumerators), which has no lattice counterpart yet (gap G4 of sweep C).
Metric (one): number of the eight A_4 values for which the sign of delta is certified (Arb root enclosures).
Kill (fixed): delta(0) certified positive, or delta not monotone in A_4 beyond the enclosures, or some A_4 > 0 with
all roots certified on the circle (this would break the mirror).
Prior art and threat: Duursma 2001/2003 (not read), Chinen arXiv:1709.03389 (read): RH for extremal enumerators is
Duursma's open problem; self-dual codes failing RH are known. Only the pencil comparison with H1 could be ours.
Threat HIGH for (b) alone.

## H8 (rank 8). Lean 4: reflection lemma and self-dual minimax for abstract scale families
Directory: `H8_lean/`. Kind: formalisation.
Statement. Formalise Definition (scale family, dual-scale structure), Lemma (Reflection) and Proposition (self-dual
minimax, convex case) of the paper for an abstract family E : X x (0,inf) -> (0,inf), without lattices.
Metric (one): number of the three statements compiled with 0 sorry and standard axioms only.
Kill (fixed): fewer than 2 of 3 after 12 iterations; or a statement that had to be weakened (then reported as such).
Prior art and threat: none (bookkeeping); low novelty. The local JEPA-LeanLM server was not reachable in this session.

---------------------------------------------------------------------------------------------------------------------

## Seeds and sweep suggestions: kept, replaced, dropped

- S1 (genus generalisation of T1): REPLACED by H6. Reason: as phrased by sweep A (one-class genus iff phi <= 0) it is
  predicted false already for Z^6; the testable core is the eigenform criterion at level > 1.
- S2 (Niemeier spectrum): KEPT as H1, with the prediction reversed (Leech is the maximum; no monotonicity in |c|).
- S3 (bridge Phi / phi): no general bridge is proposed (the paper already shows neither index determines the other).
  KEPT in two restricted forms: H1(d) inside a genus, and H2/H5 on the scale side (least favourable potential).
- S4 (Duursma zeta of extremal codes): REPLACED by H7. Reason: RH for extremal codes is Duursma's open problem
  (2001); the kept check up to length 192 is not new.
- S5 (asymptotics in the rank, random lattices): KEPT as H3, with the prediction of sweep A's H-3 ("decreases with
  n") replaced by "bounded phi, governed by zeta tails; (sigma* - n/2)/n of order 1/24".
- Dropped: sweep A H-2 (density of real parts for Leech: application of Lee/Righetti, judged incremental; the pencil
  remark of H1 records the related zero-free strip), H-4 (sigma~ against Epstein energy: weak, likely to need
  reformulation), H-6 (rate of approach: rests on Bombieri-Mueller, not read). Sweep B H-B4 (global certified lower
  bound for Phi_3: failed in F8-A2 and is beyond a 45 min budget), H-B6 and sweep C H5 (d = 5, 6, 7: Tier X only, no
  statement that can be closed in the budget), sweep C H1(ii) (Danskin residual: automatic by symmetry, see H5(b)),
  sweep C H6 (overlaps the dropped density question). Signed-graph and Frank-Kasper analogies: vocabulary only.

## What the paper must say whatever the outcome (from the sweeps, not a hypothesis)
phi = sigma_L - d/2 (Stroembergsson-Soedergren) and the A3 method is Bombieri-Mueller / Righetti; the bound 1.412 is
the dominant-term bound; Phi_4 = 0 and the inner minimiser in d = 3 are Luo-Wei 2026 (unrefereed preprints, tier L);
Phi is a maximin-efficiency criterion in the sense of optimal design.
