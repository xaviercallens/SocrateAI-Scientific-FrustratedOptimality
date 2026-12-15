# F13-T3 result: C2 in dimension 3, the Pareto front of (N(L), N(L*)) is the Bain arc

Producer report, 2026-12-15. NOT yet verified by a second agent. Preregistration: ../PREREG.md, section T3 (unchanged).
Log: LOG.md (4 iterations it01-it04 plus diagnostics p01-p05; about 15 min CPU on cores 2,3, of 75 allowed).

Tiers: [C] proof by hand (below), [B] certified in Arb (python-flint 0.9.0, 128 bits), [L] cited, [X] floating point.
Notation as F12-H1: L a lattice of covolume one in R^3, N(L) its minimal squared norm, L* the dual, m0 = (1 + sqrt2)/2,
BCT(tau) the body-centred tetragonal lattice with (c/a)^2 = tau, scaled to covolume one; the arc is
{BCT(tau): 1 <= tau <= 2} (BCC at tau = 1, mcc at tau = sqrt2, FCC at tau = 2). On the arc
N(tau) = Darc(tau)^(-1/3), N*(tau) = Garc(tau)^(1/3), Darc = 16 tau/(2+tau)^3, Garc = (tau+1)^3/(4 tau^2)
(F12-H1, verified). L' dominates L if N(L') >= N(L) and N(L'*) >= N(L*) with one inequality strict.

## 1. Statement obtained

**Theorem C2(3) [B, with one classical input [L]].** Let L be a lattice of covolume one in R^3. Either L is isometric to
an arc lattice BCT(tau), 1 <= tau <= 2, or L is strictly dominated by an arc lattice. Arc lattices do not dominate each
other. Hence the Pareto-optimal lattices for (N(L), N(L*)) are exactly the arc lattices, and the Pareto front in the
(N, N*) plane is the curve tau -> (N(tau), N*(tau)), tau in [1, 2].

Moreover, if N(L) >= N(L*) and N(L) >= m0, then either L is on the arc or the arc lattice with the same N strictly
dominates it, or (localisation leaves of type "dominated") an explicit arc lattice tau' does.

Classical input [L]: FCC is the unique lattice of R^3 maximising N at covolume one (Gauss; Hermite constant
gamma_3^3 = 2). Not re-read here; also used by F12-H1. It is used to know N(L) <= N(FCC) (the arc function g is
defined only up to N(FCC)).
Inputs from F12-H1 (verified there, accept_with_notes): Lemma 1 (reduced basis P = (t2, t3, a, b, c)), Lemma 2 (bounds of
the root box, R_y formula for the dual), the arc representative P(tau) and the BCT formulas for N and N*.

| part of the preregistered goal | obtained | tier |
|---|---|---|
| (a) local lemma on the whole arc + duality reduction | yes, but in a different form: not a P-space tube lemma (which cannot reach FCC, p01) but the U-lemma in FCC-frame metric coordinates + the 2D Lemma W; covers tau in [4/3, 2] in one piece. Duality reduction proved by hand (section 3.5) | [B] + [C] |
| (b) certified localisation | yes: 135 920-leaf Arb certificate. Deviation: it is the certificate of a NEW float tree (it02), not of the F12 it12 tree, whose excluded tube is no longer needed | [B] |
| (c) second-order lemma at the FCC end | yes, in exact form: Lemma W is an all-orders statement on the 2-dimensional space of diagonal (orthorhombic) strains, where the verifier located the second-order degeneracy; the 3 off-diagonal directions are first order (U-lemma) | [C] + [B] |
| metric | **f = 1.0** (whole arc tau in [sqrt2, 2] covered by a certified local lemma, localisation certified); baseline f = 0 (F12: 0.737 local coverage in fixed-tau form, localisation float only) | - |
| kill | **not triggered**: no lattice off the arc that is not dominated; Arb certificates close; float cross-check p04 finds none | - |

## 2. Why the P-space tube cannot reach FCC, and the change of coordinates (diagnostics p01-p03, [X] and exact)

p01 [X]: in the F12 parameters P, the first-order cone margin of a tube lemma around the arc (tests that vanish on the
arc) is -0.53 at mcc and decays linearly to 0 at FCC (-4.2e-4 at tau = 1.999). This is the verifier's remark: at FCC,
N* is stationary to first order on the diagonal strains.

Metric coordinates. C0 = columns (1,0,1), (0,1,1), (0,-1,1) is a basis of D3 (= FCC) with det 2. For a reduced
parameter P with Gram matrix G(P), put M = C0^-T G(P) C0^-1. Then L = T D3 with T^T T = M (T = B C0^-1, B a basis
with Gram G), so N(L) = min_{v in D3} v^T M v / (4 det M)^(1/3) and N(L*) = min_{w in D3*} w^T M^-1 w (4 det M)^(1/3),
D3* = Z^3 u (Z^3 + (1/2,1/2,1/2)). Exact check (p03_frames.py, Fractions): M(P(tau)) = lambda diag(1, 1, tau/2) at 29
rational tau in (1, 2] (a rational identity whose cleared form has degree <= 3, so this proves it). So the arc is the
tetragonal line of the diagonal (face-centred orthorhombic, FCO) family. A second frame C1 = columns (-1,-1,0),
(-1,0,-1), (0,-1,-1) (det 2) gives M(Q1) ~ I for the second reduced representative Q1 = (1/2,1/2,3/4,3/4,1/4) of FCC.
Signed permutation matrices are automorphisms of D3 and D3*; conjugating M by them permutes the diagonal and permutes
the off-diagonal entries up to sign. So one may assume diag(M) = (x, y, z) with x >= y >= z (the chamber).

p02 [X]: in these coordinates the 3 off-diagonal directions have a first-order margin of about -0.79 at FCC and
-0.68 or better on the chamber x/z <= 1.12: the degeneracy sits only in the 2 diagonal directions, which Lemma W
handles exactly.

## 3. Proof

### 3.1 Lemma W (FCO family, all orders) [C]
Let x >= y >= z > 0, xyz = 1, y <= 2z, and s := y + z >= s_BCC := 3 * 2^(-2/3) (= 1.88988...). Put S := 1/x + 1/y + 1/z.
Then s <= 2, and S <= S_arc(s) := 2/y* + y*^2, where y* in [1, 2^(1/3)] is the unique solution of y* + y*^(-2) = s;
equality holds if and only if x = y.

Proof. p := yz = 1/x <= 1 (x is the largest of three numbers of product 1). S = p + s/p. Since s >= 2 sqrt(p) >= 2p >= 2p^2
> p^2, dS/dp = 1 - s/p^2 < 0: for fixed s, S is strictly decreasing in p. Write z = s - y; y >= z and y <= 2z mean
y in [s/2, 2s/3]; there p(y) = y(s - y) is strictly decreasing, and the constraint x >= y reads h(y) := y^2 (s - y) <= 1,
with h'(y) = y(2s - 3y) > 0 on (s/2, 2s/3): h is strictly increasing. Feasibility at y = s/2 needs s^3/8 <= 1, so
s <= 2. Also h(2s/3) = 4s^3/27 >= 4 s_BCC^3/27 = 1 (s_BCC^3 = 27/4). Hence the feasible set is [s/2, yhat] with
h(yhat) = 1, i.e. x = y at yhat: the arc point x = y = yhat, z = 1/yhat^2, so yhat + yhat^(-2) = s and yhat = y*
(t -> t + t^(-2) is strictly decreasing on [1, 2^(1/3)] from 2 to s_BCC). On the feasible set p(y) >= p(y*) with
equality iff y = y*, hence S <= S_arc(s), with equality iff y = y* iff x = y. QED

Translation. For the FCO lattice with metric diag(x, y, z) on D3, (0,1,1) in D3 and (1/2,1/2,1/2) in D3* give
N <= s 4^(-1/3) and N* <= S 4^(-2/3) (covolume one, xyz = 1). On the arc x = y these are equalities, and with
tau = 2 z/x (M(P(tau)) ~ diag(1,1,tau/2)) they are N(tau), N*(tau) (BCT formulas of F12; checked again in p04 to 1e-6).
So the arc function g (N(tau) -> N*(tau), tau in [1, 2], strictly decreasing, g'(N(FCC)) = 0 because
dGarc/dtau = 0 at tau = 2) satisfies g(s 4^(-1/3)) = S_arc(s) 4^(-2/3), and Lemma W says:
phi_F(x, y, z) := S 4^(-2/3) - g(s 4^(-1/3)) <= 0, with equality iff x = y.

### 3.2 U-lemma [B] (ulemma.py, output it01_ulemma.txt, rerun it01_ulemma_final_rerun.txt)
Normalise z = 1: M = [[X, U1, U2], [U1, Y, U3], [U2, U3, 1]]. Let
p_i(M) = v_i^T M v_i (4 det M)^(-1/3), v_i in {(0,1,1), (0,1,-1)};  q_j(M) = w_j^T M^-1 w_j (4 det M)^(1/3),
w_j in {(1,1,1), (1,1,-1), (1,-1,1), (-1,1,1)}/2;  f_ij = q_j - ghat(p_i), where tau1 = 5/4, N1 = N(tau1), and
ghat(N) = g(N1) + g'(N1)(N - N1) for N < N1, g(N) on [N1, N(FCC)], g(N(FCC)) above: C^1 and nonincreasing.
At U = 0 all f_ij are equal to phi_F(X, Y, 1) (all four q_j equal S 4^(-2/3), both p_i equal s 4^(-1/3)).

**Claim (certified).** For every (X, Y) with 1 <= Y <= X <= 3/2 and (Y + 1)^3 >= sigma^3 X Y, sigma^3 = (2+tau1)^3/(4 tau1)
= 2197/320 (equivalently p_i(X, Y, 0) >= N1), and every U in [-1/20, 1/20]^3, U != 0, some (i, j) has
f_ij(X, Y, U) < f_ij(X, Y, 0).

Proof scheme. Branch and bound over (X, Y) boxes (42 boxes, 17 skipped as outside the chamber or the region). For each,
the surface |d|_inf = 1 of directions is covered by 15 060 direction boxes Wd (in total) such that, for some (i, j),
sup over the cone hull {(X, Y, s d): s in [0, 1/20], d in Wd} of grad_U f_ij . Wd < 0 (certain Arb comparison; gradients
by forward differentiation over Arb; ghat' enclosed through a 4096-cell grid in tau with range tables). By the mean value
theorem along U -> theta U, f_ij(X, Y, U) - f_ij(X, Y, 0) = |U|_inf grad f_ij(xi) . d < 0. 40 s.
Checks: p05 [X] compares the Arb gradient enclosures with numpy finite differences of an independent implementation
(matrix inverse, brentq inversion of the arc) at 300 random points: 0 of 7 200 partials outside (worst excess 2.3e-10).

### 3.3 Consequence: the region R [C from 3.1, 3.2]
Let R_sym be the set of metrics M (any frame of D3) whose diagonal, sorted d1 >= d2 >= d3, and off-diagonal o satisfy
d1 <= (3/2) d3, (d2 + d3)^3 >= sigma^3 d1 d2 d3, |o| <= d3/20. If M(L) is in R_sym, N(L) >= m0 and (Gauss [L])
N(L) <= N(FCC), then L is on the arc or strictly dominated by the arc lattice A with N(A) = N(L).
Proof. Conjugate to the chamber and normalise: (X, Y, U) is in the domain of the U-lemma. N(L) <= p_i(M) and
N(L*) <= q_j(M) for all i, j. As N(L) is in [m0, N(FCC)], inside [N1, N(FCC)], and ghat is nonincreasing with ghat = g on
that interval, g(N(L)) = ghat(N(L)) >= ghat(p_i(M)). So phi(L) := N(L*) - g(N(L)) <= f_ij(M) for every (i, j). If U != 0,
the U-lemma gives phi(L) < f_ij(X, Y, 0) = phi_F <= 0 (Lemma W applies: y/z = Y <= 3/2 < 2, and the normalised
s = (y+z)/(xyz)^(1/3) satisfies s 4^(-1/3) = p_i(X, Y, 0) >= N1 > N(1) = s_BCC 4^(-1/3)). If U = 0
and X > Y, phi(L) <= phi_F < 0. If U = 0 and X = Y, L is the arc lattice tau = 2/X. phi(L) < 0 means that the arc
lattice with the same N (it exists since m0 <= N(L) <= N(FCC)) has a strictly larger N*. QED

### 3.4 Localisation [B] (loc_float.py hints, loc_arb.py certificate, outputs it02, it03)
Domain: reduced parameters P (Lemma 1 of F12-H1) with D(P) <= Dmcc = 40 sqrt2 - 56, i.e. N(L) >= m0. They lie in the
root box [0,1/2]^2 x [3/4, 0.871] x [3/4, 1.011] x [-0.4355, 0.4355] (float64 endpoints; the inclusions
sqrt(4 Dmcc/3) < 0.871, 16 Dmcc/9 < 1.011, sqrt(4 Dmcc/3)/2 < 0.4355 are asserted in Arb at start).
**Claim (certified).** Every P in the root box satisfies at least one of: D(P) > Dmcc; a > b or |c| > a/2; x^T G x < 1 for
one of 13 vectors x in {-1,0,1}^3; strictly dominated by an explicit arc lattice tau' (exact rational,
Darc(tau') <= D checked exactly, R_y^3 < Garc(tau') D^2 for one of 24 dual vectors y); M(P) in R_sym in frame C0 or C1.
Certificate: the float tree (it02, 135 920 leaves, 4.6 s) is replayed in Arb from the root; endpoints are the float64
numbers taken as exact rationals, children share the IEEE midpoint, so the leaves tile the root box by construction;
each leaf is re-tested in outward-rounded interval arithmetic with exact arb endpoints. Result: 135 920 leaves, every
hint confirmed (0 repairs, 0 failures), 87 s. Tests used: D > Dmcc 11 188; reduction 8 974; A_x < 1 37 008; dominated
54 125; in R via C0 21 407, via C1 2 218. The Gauss test (D < 1/2) is never needed by the tree.

### 3.5 Assembly [C]
(i) FCC half, N(L) >= N(L*). If N(L) < m0, then N(L*) <= N(L) < m0 = N(mcc) = N(mcc*): mcc dominates L strictly in both
coordinates. If N(L) >= m0, take a reduced basis: P is in the root box with D <= Dmcc and is reduced, so by 3.4 it is
dominated by an arc lattice or M(P) is in R_sym; in the second case 3.3 applies.
(ii) Duality. BCT(t) = diag(1,1,t) BCC0 with BCC0 = Z^3 u (Z^3 + (1/2,1/2,1/2)); its dual is diag(1,1,1/t) D3 (D3* = BCC0,
D3 = BCC0*). The map K(x,y,z) = ((x+y)/2, (x-y)/2, z/2) sends D3 onto BCC0 (it sends (1,1,0), (1,-1,0), (0,0,2), (1,0,1) to
(1,0,0), (0,1,0), (0,0,1), (1/2,1/2,1/2)), and K = diag(1/sqrt2, 1/sqrt2, 1/2) R with R the orthogonal map
(x, y, z) -> ((x+y)/sqrt2, (x-y)/sqrt2, z); so D3 = R^-1 diag(sqrt2, sqrt2, 2) BCC0 and, R commuting with diag(1, 1, 1/t),
BCT(t)* = R^-1 diag(sqrt2, sqrt2, 2/t) BCC0 = sqrt2 R^-1 BCT(sqrt2/t).
So the dual of the arc lattice tau is similar to the arc lattice 2/tau, and at covolume one N(arc 2/tau) = N*(arc tau).
If N(L) < N(L*) and L is not on the arc, L* (covolume one) has N(L*) > N((L*)*) = N(L) and is not on the arc (the dual
of an arc lattice is an arc lattice); by (i) some arc lattice A dominates L* strictly, and the arc lattice A* dominates
L strictly: N(A*) = N*(A) >= N*(L*) = N(L) and N*(A*) = N(A) >= N(L*), one strict.
(iii) Arc lattices are pairwise incomparable: on [1, 2], Darc is strictly decreasing (Darc' = 32(1 - tau)/(2+tau)^4), so N
is strictly increasing, and Garc is strictly decreasing (d log Garc/dtau = (tau - 2)/(tau(tau + 1))). If L off the arc
dominated an arc lattice A, then the arc lattice A' that strictly dominates L would dominate A strictly: impossible
by (iii). Hence the Pareto set is exactly the arc. QED

## 4. Controls and checks
- Planted faults (it04): U-lemma with one dual and one primal vector only: FAILED at once. Localisation without frame
  C1: FAILED on 20 leaves around Q1 (FCC is not dominated, so these boxes cannot be closed); run stopped there.
  A first localisation control (arc N*^3 lowered by 1%) was a bad control (that weaker statement remains true outside R)
  and was stopped; logged.
- p04 [X], independent enumeration of N and N* (|k| <= 4) on 37 606 random lattices of the U-lemma region with N >= m0:
  max (N* - g(N))/|U|_inf = -0.667 for U != 0; on the diagonal max (N* - g(N))/(X - Y)^2 = -0.403. No counterexample.
- Both certificates rerun with the final scripts (it01_ulemma_final_rerun.txt, it03_loc_arb_final_rerun.txt):
  identical counts.

## 5. What is NOT shown
- Not verified by a second agent (producer != verifier: this report needs an independent verifier).
- Computer-assisted (Tier B): relies on python-flint/Arb and on my scripts; hand lemmas not formalised.
- Gauss (FCC uniquely maximises N in 3D) is cited [L], not proved here; the original was not read.
- Only d = 3 and only the tropical (a -> infinity) problem: nothing about the energies V_{a,u} at finite a (C4).
- The localisation tree is new (it02); the F12 it12 tree was not certified (it is superseded, not repaired).
- The float tree is only a hint; but the certificate depends on the exact float64 values it stores (scratch/loc_tree.bin);
  loc_float.py regenerates it deterministically.
- No novelty claim. Whether this Pareto statement is in the literature (Berge-Martinet dual-Hermite circle, Conway-Sloane
  isodual lattices) was not established: "not found" is not "new".

## 6. Reproduction (cores 2,3)
    cd experiments/F13_conjectures/T3
    PYN="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-jax-uv/bin/python -I"   # numpy, scipy
    PYA="taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I"      # python-flint (Arb)
    $PYN p01_margins.py; $PYN p02_fccmargin.py          # float diagnostics, < 1 min
    $PYA p03_frames.py                                   # exact frames, 1 s
    $PYA ulemma.py 3/2 5/4 1/20                          # U-lemma, CERTIFIED, about 1 min
    $PYN loc_float.py 1/20 3/2 5/4 4e6                   # float tree -> scratch/loc_tree.npz, 5 s
    $PYN npz2bin.py                                      # -> scratch/loc_tree.bin
    $PYA loc_arb.py 1/20 3/2 5/4                         # localisation, CERTIFIED, about 1.5-2 min
    $PYA ulemma.py 3/2 5/4 1/20 1/16 FAULT               # planted fault: must FAIL
    $PYA loc_arb.py 1/20 3/2 5/4 scratch/loc_tree.bin FAULT   # planted fault: must FAIL (about 40 s)
    $PYN p04_crosscheck.py                               # float cross-check, a few min
    $PYA p05_unit_arb.py; $PYN p05_unit_np.py            # gradient unit test
