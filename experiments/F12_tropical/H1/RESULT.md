# F12-H1 result: max-min of (N(L), N(L*)) in dimension 3

Producer report, 2026-12-15. Not yet verified by a second agent. Hypothesis, metric, kill criteria and budget are
those of ../HYPOTHESES.md (unchanged). Log: LOG.md (12 iterations, about 42 min CPU on cores 2,3).

Tiers: [C] proved by hand (proof below), [B] certified with Arb (python-flint, 128 bits) and exact rational
arithmetic, [L] cited, [X] floating point.

Notation: L a lattice of covolume one in R^3, L* its dual, N(L) the minimal squared norm, m0 = (1 + sqrt2)/2 =
1.2071067811865..., mcc = BCT with c/a = 2^(1/4). "Arc" = BCT(c/a), 1 <= c/a <= sqrt2, parametrised by
tau = (c/a)^2 in [1, 2] (BCC tau = 1, mcc tau = sqrt2, FCC tau = 2). L' dominates L if N(L') >= N(L) and
N(L'*) >= N(L*) with one strict inequality; L is Pareto-optimal if nothing dominates it.

## 1. What was obtained (summary)

| part | statement actually obtained | tier | kill |
|---|---|---|---|
| (a) | **Theorem A.** For every lattice L of covolume one in R^3, min(N(L), N(L*)) <= (1 + sqrt2)/2, with equality if and only if L is isometric to mcc. | **[B]** (hand lemmas [C] + Arb branch and bound, 74 785 boxes + Arb local lemma, 965 boxes + exact Q(sqrt2) arithmetic) | not triggered |
| (a) metric | 0 counterexamples in 1.2e6 random lattices + 1.04e7 hill-climb evaluations + 1 520 SLSQP ascents | [X] | - |
| (b) | NOT proved. 0 counterexamples (same samples; 19 values of the trade-off parameter s, every best local maximum is the arc point, max arc excess 8.5e-11 against a threshold of 1e-6). Partial results in section 4. | [X], partial [B] | not triggered |
| (c) | The statement as written has the wrong sign. With the sign corrected and the kissing-number correction (which is zero on the open arc), the c/a mismatch at a = 40 is 0.0207 (u = 0.1) and 0.0186 (u = 10). | [X] | **TRIGGERED** (0.0207 > 0.01) |
| (c) post hoc | N(L*) - N(L) = log(u)/(pi a - Gamma), Gamma = 31.556 (closed form), reproduces the 28 phases to 0.0011 in c/a at a = 40, 0.0006 at a = 24, 0.0005 at a = 16, 0.0038 at a = 12. Found after seeing the data. | [X], post hoc | - |

Consequence for H4: its kill criterion "the maximum of min(N, N*) at mcc is not strict in all 5 directions" is not
triggered: the local lemma (section 3, step 4) certifies a strict conical maximum in all directions [B]. A float
estimate of the slope is given in section 3.6 [X].

## 2. Metric of the hypothesis (counterexample search) [X]

Parametrisation used everywhere (common.py): P = (t2, t3, a, b, c),
G(P) = [[1, t2, t3], [t2, a + t2^2, c + t2 t3], [t3, c + t2 t3, b + t3^2]], det G = D = ab - c^2;
N = min_x x^T G x / D^(1/3), N* = min_y y^T G^-1 y D^(1/3) (enumeration |x_i| <= 3).

- it01: 1.2e6 uniform random lattices: 0 counterexamples to (a), 0 to (b). Best min(N, N*) = 1.19209.
- it02: random hill-climb of F_s = min(N, N* - s), 13 values of s, 1.04e7 evaluations, every visited point tested:
  0 and 0. Best 1.2067825. The optimiser is weak on this nonsmooth problem (logged as such).
- it03: epigraph form (max tau subject to all vector constraints >= tau) with SLSQP, 19 values of s in
  [-0.08, 0.08], 80 starts each (1 520 ascents): 0 and 0. For every s the best local maximum is on the arc
  (F_s equals the arc optimum to 1e-8 = resolution of the arc grid); s = 0 gives mcc to 1e-16. For s > 0 a second,
  lower local maximum exists (values 1.1915 to 1.1935), dominated by the arc.

Metric: **0 counterexamples**; proof status of (a): **proved at Tier B** (next section).

## 3. Theorem A and its proof

**Theorem A [B].** max over 3D lattices of covolume one of min(N(L), N(L*)) = (1 + sqrt2)/2, and the maximum is
attained only at mcc (up to isometry).

Scale-invariant form: for any lattice L in R^3, min(N(L) covol(L)^(-2/3), N(L*) covol(L)^(2/3)) <= m0.

### 3.1 Lemma 1 (reduced basis) [C]
Let L be a lattice in R^3 scaled so that its minimal squared norm is 1. Then L has a basis (v1, v2, v3) with
|v1|^2 = 1 = N(L)-unnormalised and Gram matrix G(P) for some P = (t2, t3, a, b, c) with
0 <= t2, t3 <= 1/2, 3/4 <= a <= b, |c| <= a/2. Moreover det G = D = ab - c^2 >= (3/4) ab.

Proof. Let v1 be a minimal vector (norm 1); it is primitive. The orthogonal projection Lambda of L on v1-perp is a
plane lattice and L/Zv1 = Lambda. Take a Gauss-reduced basis (w2, w3) of Lambda: a = |w2|^2 <= b = |w3|^2,
|c| <= a/2 with c = w2.w3 (shortest vector, then shortest vector outside Zw2, then w3 -> w3 + k w2). Lift:
v_i = w_i + t_i v1 in L, and adding multiples of v1 gives |t_i| <= 1/2. (v1, v2, v3) generates L. Replacing v2 by
-v2 changes (t2, c) into (-t2, -c) and keeps a, b, |c| <= a/2; same for v3; so t2, t3 >= 0 can be assumed. The Gram
matrix is G(P) by direct computation, and G = T^T diag(1, M) T with T = [[1, t2, t3], [0, 1, 0], [0, 0, 1]],
M = [[a, c], [c, b]], so det G = ab - c^2. Since v2 is not shorter than v1: a + t2^2 >= 1, hence a >= 3/4. Finally
c^2 <= a^2/4 <= ab/4 gives D >= (3/4) ab. QED

### 3.2 Lemma 2 (necessary conditions) [C]
With P as in Lemma 1 and after rescaling to covolume one: N(L) = D^(-1/3). For x, y in Z^3 \ {0}:
(i) A_x(P) := (x1 + t2 x2 + t3 x3)^2 + a x2^2 + 2c x2 x3 + b x3^2 = x^T G x >= 1;
(ii) y^T G^-1 y = R_y(P)/D with R_y(P) := D y1^2 + b z2^2 - 2c z2 z3 + a z3^2, z_i = y_i - t_i y1, and
N(L*) <= (R_y/D) D^(1/3).
Hence, if min(N(L), N(L*)) >= m0, then
(1) D <= Dmax := m0^-3 = 40 sqrt2 - 56 = 0.568542...;
(2) A_x(P) >= 1 for all x;
(3) R_y(P)^3 >= m0^3 D^2 for all y;
(4) a <= sqrt(4 Dmax/3) < 0.871 and b <= 16 Dmax/9 < 1.011 (from D >= (3/4) ab, a <= b, a >= 3/4).

Proof. (i) is the minimality of v1. For (ii): G^-1 = T^-1 diag(1, M^-1) T^-T, T^-T y = (y1, y2 - t2 y1,
y3 - t3 y1), M^-1 = [[b, -c], [-c, a]]/D. The normalisation to covolume one multiplies G by D^(-1/3) and G^-1 by
D^(1/3). (1) is N = D^(-1/3) >= m0; m0^3 = (7 + 5 sqrt2)/8 and 8/(7 + 5 sqrt2) = 40 sqrt2 - 56. (3) is
(R_y/D)^3 D >= m0^3. (4): ab <= 4D/3 <= 4 Dmax/3 = 0.75806, so a^2 <= 0.75806 and b <= 0.75806/(3/4). QED

So every lattice with min(N, N*) >= m0 has a parameter in the root box
Box0 = [0, 1/2]^2 x [3/4, 0.871] x [3/4, 1.011] x [-0.4355, 0.4355] satisfying (1), (2), (3), a <= b, |c| <= a/2.

### 3.3 Lemma 3 (the point of mcc) [C, exact arithmetic]
P0 = (sqrt2 - 1, sqrt2 - 1, 2 sqrt2 - 2, 2 sqrt2 - 2, 4 sqrt2 - 6) is the parameter of mcc in the basis
v1 = (1,1,1)/2, v2 = (1,-1,1)/2, v3 = (-1,1,1)/2 (coordinates (x, y, z 2^(1/4)), rescaled); it is the only
parameter of mcc in the domain of Lemma 1 (it04_mccreps.py: exhaustive exact enumeration over the 42 lattice
vectors of squared norm <= 3.01 in units of the square edge). D(P0) m0^3 = 1 exactly, and N(mcc) = N(mcc*) = m0
(direct computation: for BCT with tau = (c/a)^2 in [1, 2], N = (2/t)^(2/3)(1/2 + t^2/4), N* = (t/2)^(2/3)(1 + 1/t^2),
t = c/a, 8 minimal vectors each for 1 < t < sqrt2; both equal (1 + sqrt2)/2 at t^2 = sqrt2).
The following 8 polynomials vanish at P0 (exact check in Q(sqrt2), it07_local.py):
h_x(P) = A_x(P)^3 - m0^3 D for x in {(1,0,0), (0,1,0), (0,0,1), (1,-1,-1)},
h_y(P) = R_y(P)^3 - m0^3 D^2 for y in {(0,1,0), (0,0,1), (1,0,1), (1,1,0)}.
For ANY basis with Gram matrix G(P) (no reduction assumed), h_x(P) < 0 implies N < m0 and h_y(P) < 0 implies N* < m0
(since N <= A_x D^(-1/3) and N* <= (R_y/D) D^(1/3)).

### 3.4 Step 4: local lemma [B]
**Claim.** For every P in B = P0 + [-1/400, 1/400]^5, P != P0, one of the 8 polynomials of Lemma 3 is < 0 at P.

Proof (it07_local.py, output it07_output_r1_400.txt). For P in B write d = P - P0. By the mean value theorem and
h_k(P0) = 0, h_k(P) = grad h_k(xi_k).d with xi_k on the segment [P0, P], inside B. Let J_k be the Arb enclosure of
grad h_k over B (explicit gradient formulas, checked against finite differences). The surface of the cube
{|d'|_inf = 1} is covered by 965 boxes W, and for each W some k has sup(J_k . W) < 0 (certain Arb comparison).
For d = |d|_inf d' with d' in W this gives h_k(P) <= |d|_inf sup(J_k . W) < 0. QED
(r = 1/100 and 1/200 fail because the enclosures are too wide; r = 1/1000 also passes.)

### 3.5 Step 5: branch and bound outside B [B]
**Claim.** Every P in Box0 that is not in B violates one of: D <= Dmax; a <= b; |c| <= a/2; A_x >= 1 for the
12 vectors x in {-1,0,1}^3 (up to sign, x != e1); R_y^3 >= m0^3 D^2 for 24 vectors y (entries in {-2..2}, primitive,
|y|_1 <= 4, up to sign).

Proof (it06_certify.py, output it06_output_r1_400.txt). The script bisects Box0 recursively (widest edge, exact
midpoints) and stops on a box when one of the above inequalities fails on the whole box (certain Arb comparison of
the polynomial evaluated on the box), or when the box is inside B (certain comparison with exact r = 1/400). It
terminates with 74 785 leaves: 261 inside B, all others excluded. The float run it05 only supplies hints (which
test to try); coverage of Box0 is by construction of the recursion in the Arb script. QED

### 3.6 Conclusion
Let L have covolume one and min(N(L), N(L*)) >= m0. By Lemmas 1 and 2 it has a parameter P in Box0 satisfying all
the inequalities of step 5, so P is in B; by step 4 and the last sentence of Lemma 3, P = P0, so L is mcc and
min(N, N*) = m0. Hence min(N, N*) <= m0 for all L, with equality only at mcc. QED

Float diagnostic [X] (diag_cone.py): to first order near P0, min(N, N*) <= m0 - c* |P - P0|_inf with c* = 0.1845
(LP over the 10 faces of the cube, gradients of the 8 first-order bounds). Not certified; the certified statement
is the strict sign of step 4.

### 3.7 Relation to the literature [L]
- Conway and Sloane, "On lattices equivalent to their duals", J. Number Theory 48 (1994) 373-382: mcc is the densest
  isodual lattice in dimension 3. NOT READ by me; statement taken from ../../LIT_REVIEW_2026-12/PHYSICS.md (which
  cites it through Conway-Sloane math/0701080, read there). Theorem A restricted to isodual lattices (N = N*) is
  that statement; Theorem A drops the isoduality assumption.
- Berge and Martinet, "Sur l'invariant d'Hermite dual", J. Number Theory 32 (1989) 14-42: the maximum of
  N(L) N(L*) in dimension 3 is 3/2 (FCC/BCC). NOT READ (zbMATH record only, per the literature review). Not used
  in the proof; consistent with it (m0^2 = 1.457 < 1.5).
- Whether max min(N(L), N(L*)) over all 3D lattices is already in the literature was not established by the
  literature review (texts of Berge-Martinet not accessible). "Not found" is not "new": no novelty claim.

## 4. Part (b): Pareto front (NOT proved)

Proved or certified pieces:
- mcc is Pareto-optimal: immediate from Theorem A [B] (a dominator would have min(N, N*) >= m0).
- FCC and BCC are Pareto-optimal, given the classical theorem that FCC is the unique maximiser of N in dimension 3
  (Gauss, Hermite constant gamma_3 = 2^(1/3)) [L, classical, original not read], applied to L and L*.
- Arc representative [C + exact]: BCT(tau) has, in the basis v1 = (1,1,1)/2, v2 = (1,-1,1)/2, v3 = (-1,1,1)/2, the
  parameter P(tau) = (t, t, a, a, c), t = tau/(2 + tau), a = 4(1 + tau)/(2 + tau)^2, c = -4/(2 + tau)^2, with
  D = 16 tau/(2 + tau)^3 and N*^3 = (tau + 1)^3/(4 tau^2); it is the only parameter in the domain of Lemma 1 for
  tau < 2 (float enumeration it10a at 8 values of tau; FCC has a second one, Q1 = (1/2, 1/2, 3/4, 3/4, +1/4)).
- Tube lemma [B] (it10_tube.py, it10_output_pieces_0_221.txt): for every tau in [sqrt2, 1.84576] (c/a from
  2^(1/4) to 1.3586) and every P in P(tau) + [-1/400, 1/400]^5, P != P(tau), one of the following fails:
  D(P) <= D(P(tau)); A_x(P) >= 1 for x in {(0,1,0), (0,0,1), (1,-1,-1)};
  4 tau^2 R_y(P)^3 >= (tau + 1)^3 D(P)^2 for y in {(0,1,0), (0,0,1), (1,0,1), (1,1,0)}.
  In words: no lattice with a reduced basis in that box weakly dominates the arc lattice tau, except itself.
  628 709 direction boxes, 221 pieces of tau. The 8 functions vanish identically on the arc (exact check at 120
  rational tau; they are rational functions of tau of degree below 100). The lemma FAILS for tau >= 1.863 with this
  method, for a structural reason: P(tau) + (1 - 2t)(1, 1, 0, 0, 0) is another basis of the same lattice and comes
  within the box near FCC.

Float only [X]:
- it12 (float interval branch and bound, 5 788 117 leaves, closes with no open box): every P in Box0 representing a
  lattice with N >= N* is strictly dominated by an explicit arc lattice, or violates the reduction, unless it lies
  within 1/400 (sup norm in P) of the arc curve P(tau), tau in [sqrt2, 1.955], or within 0.0085 of the two FCC
  points Q0 = P(2), Q1. The Arb certificate of this run was NOT obtained (stopped for budget), so this is Tier X.
- The same run with radius 1/2400, which is what the tube lemma needs in order to conclude "exactly on the arc"
  (the matching argument costs a factor 5.95), was aborted at 8.9e6 leaves.

Status of (b): supported by all numerics, no counterexample, not proved. What a proof would still need: (1) the
Arb certificate of a branch and bound with tube radius <= rho/5.95; (2) a tube lemma near the FCC end with the
constraints t2, t3 <= 1/2 and a second-order term; (3) duality gives the BCC half.

## 5. Part (c): comparison with the 28 BCT phases of F11-E [X]

Data: ../../F11_rust_phase/runs/family_v2.jsonl (28 ground states that are BCT and not FCC/BCC/mcc), script
it08_partc.py, table in it08_output.txt.

- Sign. With V = (theta_L(a) - 1) + u (theta_L*(a) - 1), u > 1 favours large N(L*): the balance is
  N(L*) - N(L) = log(u)/(pi a), not N(L) - N(L*) as written in H1(c). All 28 phases have
  sign(N* - N) = sign(log u). With the written sign the c/a error reaches 0.13.
- Kissing-number correction: on the open arc L and L* both have 8 minimal vectors, so log(8/8) = 0: no correction.
- Sign-corrected tropical prediction against F11-E, maximum |c/a error|: 0.0485 (a = 12), 0.0238 (a = 16),
  0.0214 (a = 24), 0.0207 (a = 40; 0.0057 when restricted to 0.5 <= u <= 2). **Kill (c) triggered** (threshold 0.01
  at a = 40), at u = 0.1 and u = 10.
- Why (post hoc, found after seeing the mismatch): along the arc the two-shell energy
  8 e^{-pi a N(t)} + 8 u e^{-pi a N*(t)} is stationary when N* - N = [log u + log(-N*'/N')]/(pi a). The slope ratio
  is 1 at mcc and changes fast along the arc; linearising at mcc gives
  **N(L*) - N(L) = log(u)/(pi a - Gamma), Gamma = (1 + f''/p^2)/m0 = 31.556**, where p = 2 sqrt2 - 8/3 and
  f'' = 12 sqrt2 - 16 are the first and second derivatives of log N along the arc with respect to log(c/a) at mcc.
  Maximum |c/a error|: 0.0038 (a = 12), 0.0005 (a = 16), 0.0006 (a = 24), 0.0011 (a = 40; 3e-5 for 0.5 <= u <= 2).
  The unlinearised two-shell arc minimiser agrees to 1e-6 at a = 24 and 40, 6e-5 at a = 16, and fails at a = 12
  (three-well regime).
- So the tropical limit is correct in direction but converges slowly: the relative correction is Gamma/(pi a), 25%
  at a = 40. Gamma/pi = 10.04 is where the two-shell arc model loses the mcc minimum; the certified spinodal of
  F9-H2 is a_h = 9.861 (comparison only, no claim).

## 6. What is NOT shown

- (b) is not proved; the certified pieces are those listed in section 4. The it12 localisation is float only.
- Theorem A is computer-assisted (Tier B), not a pure hand proof. It relies on python-flint/Arb ball arithmetic and
  on my scripts; it has not been checked by a second agent, and the hand lemmas have not been formalised.
- The uniqueness of the mcc parameter in the reduced domain (it04) is not needed for Theorem A (steps 4 and 5 find
  the only admissible point); it is a consistency check.
- Nothing is shown about energies V_{a,u} at finite a: Theorem A is about the a -> infinity (tropical) problem.
  The formula of section 5 is a fit-free heuristic checked on 28 points, not a theorem; it was derived after
  seeing the data.
- No novelty claim for Theorem A (see 3.7). The Conway-Sloane and Berge-Martinet papers were not read.
- Quantitative conical gap (the constant needed by H4) is only a float estimate (c* = 0.1845 in the sup norm of P).

## 7. Reproduction

    cd experiments/F12_tropical/H1
    PYN="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-jax-uv/bin/python -I"   # numpy, scipy
    PYA="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I"      # python-flint (Arb)
    $PYN it01_random.py 1                      # 20 s
    $PYN it02_ascent.py 2 1000 800             # 3 min
    $PYN it03_slsqp.py 3 20; $PYN it03_slsqp.py 7 60      # 1 + 3.5 min
    # Theorem A
    $PYA it04_mccreps.py                       # exact, 1 s
    $PYA it07_local.py 1/400                   # local lemma, 1 s
    $PYN it05_bnb.py 0.0025 3e6                # float hints, 2 s
    $PYN npy2txt.py leaves_0.0025.npy
    $PYA it06_certify.py leaves_0.0025.txt 1/400          # Arb certificate, 6 s
    $PYN diag_cone.py
    # part (c)
    $PYN it08_partc.py ../../F11_rust_phase/runs/family_v2.jsonl
    # part (b), partial
    $PYN it10a_arcreps.py
    $PYA it10_tube.py 1/400 300 0 221          # tube lemma, 80 s
    $PYN it11_bnb_b.py 3e6 1/400 17/2000       # float, 4 min CPU, writes leavesb.raw (530 MB)
    $PYA it12_certify_b.py leavesb.raw 1/400 17/2000      # NOT finished (too slow as written, see LOG it12)

Scratch files left in this directory and listed in .gitignore (deletion was not allowed): leavesb.npy (816 MB,
aborted it11), open_b.npy (379 MB), leavesb.raw (530 MB), leaves_*.npy, leaves_*.txt. They can be removed.
