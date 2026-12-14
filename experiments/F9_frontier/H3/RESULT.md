# H3 result: zeta-tail structure of the Epstein zeta of rootless / extremal even unimodular lattices

Date 2026-12-14. Tiers: [C] proved here, [L] cited, [B] certified (Arb 256 bit, python-flint 0.9.0), [X] floating point.
Outcome: PARTIAL. (a) kept, (b) killed as written (one clause), (c) survives its kill test as Tier X evidence only.

Notation. k = weight = rank/2, u = s - (k-1), Delta_k = Delta E_{k-12} (normalised), tau_k its coefficients,
e_p = p^-(k-1), X = p^-u z_p, g_p(X) = (1 - e_p X)(1 - X)/(1 - tau_k(p) e_p X + e_p X^2),
A(u) = log g_2(-2^-u), M(u) = sum_{p>=3} -log g_p(p^-u), h = A - M. Model "inf": e_p = 0, G = 1/zeta(u).

## 1. What is established

### (a) Ranks 32 and 40 [C + B, with the cited tools of F8-A3]
Statement. Let L be an even unimodular lattice of rank 2k, k in {12, 16, 20}, with no vector of norm 2. Then
Z_L(s) = c_k (zeta(s) zeta(s-k+1) - L(Delta_k, s)) and sup Re rho = k - 1 + u_k with

    u_12 in [1.92634170047337144332770609433532, 1.92634170047337144332771611113743]   (control, contains the F8 bracket)
    u_16 in [1.94741268217804388037977794541768, 1.94741268217804388037978795381873]   rank 32: sigma* = 16.9474126821780438803797...
    u_20 in [1.94102714496076883371946961358949, 1.94102714496076883371947962199055]   rank 40: sigma* = 20.9410271449607688337194...

each of width 1.0e-23. So phi(L) = 0.94741268217804388038 (rank 32) and 0.94102714496076883372 (rank 40), the same
for every such lattice. The upper end is the point where h changes sign (the torus point z_2 = -1, z_p = +1, p >= 3).

Proof (changes with respect to experiments/F8_decisive/A3_leech_sup/CERTIFICATE.md; everything else is word for word
with 11 replaced by k - 1).
1. [C + L] dim M_k = 2 and dim S_k = 1 for k = 12, 16, 20 (classical dimension formula, cited, not re-derived), and
   theta_L is in M_k with a(0) = 1, a(1) = 0; hence theta_L = E_k - c_k Delta_k, c_k = -2k/B_k, and the Dirichlet
   series is c_k (zeta(s)zeta(s-k+1) - L(Delta_k,s)). Delta_k = Delta E_{k-12} is the normalised eigenform; the script
   checks the Hecke relations at 4, 6, 9, 10, 15 on the exact integer coefficients [B, exact arithmetic].
2. [L Deligne] |alpha_p| = |beta_p| = p^((k-1)/2), so c_{p,j} = (1 + p^((k-1)j) - alpha^j - beta^j)/j
   >= (p^((k-1)j/2) - 1)^2/j > 0. This is all that Theorem R, Lemma E, the monotonicity of M and the range to infinity
   use. In Theorem R(b) the non-vanishing constant is c_{2,1} = 1 + 2^(k-1) - tau_k(2) > 0.
3. [B] Lemma E branch condition m_2 + M < 2 pi at u = 1.8: 0.6306 (k = 16), 0.6322 (k = 20), 0.6358 (k = 12).
4. [C + B] Lemma P2 analogue (|l_2(u, theta)| >= A(u) for all theta, u >= 1.8) RE-PROVED, not assumed: same
   inequality f(phi) - f(0) >= 4 Y^3 sin^2(phi/2) B(Y) with C_j = c_{2,j} 2^-(k-1)j, Y = 2^-u, truncation K = 60 and the
   tail bound with rho = (1 + e_2 + 2 sqrt(e_2)) Y. Arb: B(2^-1.8) >= 0.014245 (k = 16), 0.014409 (k = 20),
   0.015218 (k = 12), 0.014434 (inf). The margin is small (B is about 0.014 against C_1 C_2 = 0.5) but certified.
5. [B] Exclusion: h < 0 at u_neg, h > 0 at u_pos (u_pos - u_neg < 1e-26), h > 0 on [u_pos, 2.45] by 126-129 boxes
   (A enclosed on the box, M at its left end), and 2 C_1 Y - m_2 > M at u = 2.45 gives all u >= 2.45.
   L(Delta_k, s) is summed to N = 8000 (k = 16), 2000 (k = 20), 40000 (k = 12) with the tail
   sum_{n>N} 2 n^(k/2 - s) <= 2 N^(k/2+1-s)/(s - k/2 - 1) (Deligne and d(n) <= 2 sqrt n).
6. [B + L Krawczyk, Kronecker, Hurwitz] Existence: Krawczyk certifies a torus zero (theta_2, theta_3, z_p = 1 for
   p >= 5) at u = u_neg - 10^-e for e = 2, ..., 23, so sup >= u_neg - 1e-23.
Files: zk.py, out_{12,16,20}.txt, zk_{12,16,20}.json.
Existence of such lattices in ranks 32 and 40 is classical (extremal lattices; from memory, source not re-read here,
not verified); the statement above is conditional on L being rootless and does not need it.

Same computation for k = 18, 22, 26 (no lattice; statement about zeta(s)zeta(s-k+1) - L(Delta_k,s) only) [B]:
u_18 = 1.93573402992626663074594..., u_22 = 1.93995772886199552156304..., u_26 = 1.94010021561618553951139...
(brackets of width 1.0e-23 in zk_*.json).

### u_inf [B + C here; the result itself is [L], prior art]
u_inf in [1.94010168374362528601745938378646, 1.94010168374362528601746939218752] is the sup of Re s over solutions
of zeta(s) = 1, by the same two-sided argument (model "inf"), and the bracket contains the root of
zeta(u)(2^u - 1) = 2^u + 1 (sign change checked in Arb at both ends).
PRIOR ART: this is Theorem 4.1 of J. Arias de Reyna and J. van de Lune, "Some bounds and limits in the theory of
Riemann's zeta function", arXiv:1107.5134, J. Math. Anal. Appl. 396 (2012) 199-214, with the same equation
zeta(sigma) = (2^sigma + 1)/(2^sigma - 1) and the value 1.94010 16837 43625 28601 74693 90525 54887... (read through
the ar5iv HTML with an automated reader; theorem number and digits as returned by it, PDF not opened). My bracket
contains that value. No novelty for u_inf; it served as the positive control with a known answer.

### (b) Metric and kill test [B]
    m = |u_16 - u_inf| / |u_12 - u_inf| = 0.53132320663669831994 +/- 1.6e-21  (< 1, as predicted)
    |u_20 - u_inf| / |u_16 - u_inf| = 0.12658479213819511833 +/- 5.9e-21
    u_12 - u_inf = -0.01375998327025384269,  u_16 - u_inf = +0.00731099843441859436,  u_20 - u_inf = +0.00092546121714354770
KILLED as written: the clause "u_16, u_20 both between u_12 and u_inf + 1e-3" fails, u_16 > u_inf + 1e-3 is certified.
The picture "u_k increases towards u_inf" is wrong: u_k approaches u_inf from the side given by the sign of tau_k(2)
(observed in the six weights 12, 16, 18, 20, 22, 26 [B]: signs -, +, -, +, -, - for tau_k(2) = -24, 216, -528, 456,
-288, -48). Also, "k -> infinity" has no meaning in the stated setting: dim S_k = 1 only for these six weights, and
only 12, 16, 20 carry lattices.
What survives of (b), as measured facts [B]: phi = u_k - 1 lies in [0.9263, 0.9475] for ranks 24, 32, 40;
|u_k - u_inf| 2^((k-1)/2) = 0.623, 1.323, 1.581, 0.670, 0.208, 0.0085 for k = 12, 16, 18, 20, 22, 26;
(u_k - u_inf)/(tau_k(2) 2^-(k-1)) = 1.174, 1.109, 1.084, 1.064, 1.048, 1.026.
Reading [X, first-order perturbation, not a theorem]: u_k - u_inf is about -(h_k - h_inf)(u_inf)/h_inf'(u_inf), with
leading term tau_k(2) 2^-(k-1) Y/h_inf' (Y = 2^-u_inf, Y/h_inf' = 1.0900); the remaining terms (e_2 Y(1-Y) and the
prime 3) account for the spread of the ratios. No proof of a rate is given here.

### (c) Ranks 48 and 72 [X only; exact coefficients are exact]
Exact [B, integer arithmetic]: extremal theta series from E_4^(3m) + sum x_i E_4^(3(m-i)) Delta^i with
x = (-1440, 125280) in rank 48 and (-2160, 965520, -27302400) in rank 72; a(3) = 52416000, a(4) = 39007332000
(rank 48), a(4) = 6218175600 (rank 72); a(n) >= 0 for n <= 50000.
Tier X (torus_x.py: n <= 20000, free angles at p <= 13, z_p = 1 beyond; sign patterns, then SLSQP, then a search for
zeros 0.01 and 0.05 above, which found none):

| series | sup u found [X] | torus point | comparison |
|---|---|---|---|
| zeta tail T_2 = sum_{n>=2} n^-u | 1.93997 | z_2 = -1 | certified u_inf = 1.94010 (truncation error 1.3e-4) |
| rank 24 (Leech) | 1.92619 | z_2 = -1 | certified u_12 = 1.92634 |
| zeta tail T_3 | 2.56464 | z_3 = -1 (z_2 = +1 or -1, only z_2^2 enters) | Arb root of zeta(v)(3^v-1) = (1+2^-v)(3^v+1): 2.56463996698304006788982008745 |
| rank 48 extremal | 2.55837 | z_3 = -1, others +1 | T_3: difference 0.0063 |
| zeta tail T_4 | 3.10101 | not a sign pattern (theta_2 = 1.743, theta_3 = 5.471, theta_p about 0.277 for p = 5..13) | best sign pattern gives only 2.88190 |
| rank 72 extremal | 3.09396 | not a sign pattern | T_4: difference 0.0070 |
| control sigma_3(n)/n^3 (E_8) | no root | - | expected (Euler product) |

Kill test (c): |(sigma*(P_48) - 23) - v_3| = 0.0063 <= 0.1: not killed. Tier X estimates: sigma*(rank 48 extremal)
about 25.558, phi about 1.558; sigma*(rank 72 extremal) about 38.094, phi about 2.094.
(sigma* - n/2)/n = 0.03860 [B], 0.0325 [X], 0.0291 [X] at n = 24, 48, 72: it DECREASES over these three ranks, so the
sub-claim "does not decrease with n" is not supported. phi itself grows (0.926, 1.558, 2.094), following the first
shell index m + 1, which is the mechanism the hypothesis proposed.

## 2. Controls
Positive, known answer: u_inf against arXiv:1107.5134 Thm 4.1 (published value inside the 1.0e-23 bracket, 22 digits); k = 12 against F8 (22 digits);
Tier X optimiser against the certified u_inf and u_12 (agreement 1.3e-4 and 1.5e-4, the truncation size).
Negative, must fail and did: Krawczyk at u_pos + 1e-12, at u_pos + 1e-6, at u = 2.5, and at u_low with the tail constant
shifted by 1e-12 and 1e-6 (each k); range-to-infinity test at u = 1.8; P2 quantity B < 0 certified at u = 1.2, 1.5, 1.6;
A < M certified at u = 1.8; tau_16(2) -> 217 moves the root to 1.9474463836 (5th digit); E_8 series has no torus root.
A Krawczyk failure is not a proof of non-existence.

## 3. What is NOT shown
- Nothing certified in ranks 48 and 72. The Tier X numbers come from a local optimiser on a 6-dimensional subtorus with
  a truncated series; in rank 72 and for T_4 the optimum is not at a sign pattern, so a higher zero elsewhere on the
  torus is not excluded. v_3 = 2.56464 as a sup is Tier X (only the root of the stated equation is certified).
- No theorem on the rate of u_k - u_inf and no limit statement (only six weights exist).
- Whether sup Re rho is attained by a zero (only approached, as in F8).
- No comparison with the random-lattice law of arXiv:1305.1333 was computed in this round; the phrase "far below the
  median" of the hypothesis is not tested here.
- Existence and classification of rootless lattices in ranks 32, 40 and of extremal lattices in ranks 48, 72 are taken
  from the literature from memory (not verified); the rank 48/72 numbers are properties of the extremal theta series.
- Not independently verified by a second agent. Lemma P2 margins are small (0.014 of 0.5).
- Budget note: torus_x.py v2 took 16 min wall (4.5 min CPU) because cores 2,3 were shared.

## 4. Prior art checked
- arXiv:1107.5134 (Arias de Reyna, van de Lune): abstract page read; Theorem 4.1 statement and digits obtained from the
  ar5iv HTML through an automated reader (not the PDF). Covers u_inf completely.
- One web search for the value 1.94010 with "a-points"; it returned a-point papers (arXiv:2204.13887, 1402.0169,
  1711.08928, 2411.13255, 2001.06663), none opened. No search was made for the values 16.947412... or 20.941027..., nor
  for zeros of zeta(s)zeta(s-k+1) - L(Delta_k,s); novelty of (a) is therefore NOT established, only "not found in one
  query". Method is Bombieri-Mueller / Righetti style as already recorded in F9 LIT_numbertheory.md.
- Conrey-Ghosh 1994 (weight 24, relevant to rank 48): not read.

## 5. Reproduce
    PY="taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I"
    for k in inf 20 16 12 18 22 26; do $PY zk.py $k > out_$k.txt; done      # 2, 8, 29, 197, 23, 16, 10 s wall
    H3_TAU2_PERTURB=1 $PY zk.py 16 > out_16_perturbed.txt                    # negative control
    $PY summary.py > out_summary.txt; $PY v3_root.py; $PY theta_extremal.py 50000
    taskset -c 2,3 /mnt/data/xdev-cache/venv-jax-uv/bin/python torus_x.py > out_torus_x.txt   # Tier X
