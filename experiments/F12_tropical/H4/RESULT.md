# F12-H4 RESULT: mcc is the lattice ground state of f_a for every a >= 24 (2026-12-15)

Producer report. **Not independently verified** (producer = verifier here; PREREG asks for a separate verifier).
Tiers: [C] proved by hand below, [B] certified with Arb (python-flint, 200 bits), [B*] certified with outward-rounded
float64 interval arithmetic in Rust (not Arb; an Arb re-check was run on a random sample only), [L] cited,
[X] float evidence.

## 1. Statement obtained

Notation of HYPOTHESES.md: V_a(L) = (theta_L(a) - 1) + (theta_{L*}(a) - 1), theta_L(a) = sum_{x in L} e^{-pi a |x|^2},
L a lattice of R^3 of covolume one, mcc = BCT(sqrt2, 2), N0 = (1 + sqrt2)/2, t = pi a.

**Theorem (A0 = 24).** For every a >= 24 and every lattice L of R^3 of covolume one,
V_a(L) >= V_a(mcc), with equality only if L is isometric to mcc.
By Poisson summation [L] V_a(L) = E_a(L) + a^{-3/2} - 1 with E_a the energy of f_a = f_{a,1}, and
f_{1/a} = a^{3/2} f_a, so the same holds for the lattice energy of f_a for a >= 24 and for a <= 1/24.

**Corollary (H1(a), same tiers).** max over L of min(N(L), N(L*)) = N0, attained only at mcc
(every certified box gives a vector of L or L* of squared norm < N0; section 5).

Tier of the theorem: [C] lemmas 1-8 + [B] near zone + [B*] far zone + [L] Minkowski reduction and Minkowski's second
theorem. Metric of H4 (explicit a0): **24**. Necessary lower limit for any such statement: a_c = 10.7445
(F9-H2 Theorem B: below a_c, FCC and BCC have lower energy than mcc).

Attempt at a0 = 20 (it06): the near zone is certified in Arb, the far zone was stopped by the CPU cap with no
verdict. a0 = 20 is not claimed.

Kill criteria: not triggered. H1(a) is not false (it is a corollary of the certificates). The maximum of
min(N, N*) at mcc is strict in all 5 directions (Lemma 2, [C]).

## 2. Idea of the proof

Three facts make "one value a0" enough.
1. Near mcc, write L = exp(S/2) mcc with S symmetric traceless. The 8 pairs of minimal vectors of mcc and mcc* give
   V_a(L)/V_a(mcc) >= (1/8) sum_k exp(t E_k(S)) - (small), E_k = N0 - (squared norm of the k-th vector in L or L*).
   The first-order parts x_k of the E_k are 8 linear forms on the 5-dimensional space of S; they sum to zero and
   have rank 5. So some E_k is positive at first order in every direction (the conical maximum of the tropical limit),
   while the second-order loss is the same in all shells and cancels at first order shell by shell (isoduality).
2. For fixed L and any set J of at most 8 pairs of vectors, t -> log((1/8) sum_J exp(t E_j)) is convex and <= 0 at
   t = 0. If it is positive at t0 it stays above its value at t0 for all t >= t0. So a certificate at a0 holds for
   every a >= a0 (Lemma 4). This is the tropical bound in a form that needs no limit.
3. The Bain arc from FCC to BCC stays within 0.0165 of N0, so counting short vectors cannot close a tube around it.
   The near zone is therefore taken long in the Bain direction: it contains FCC and BCC.

## 3. Lemmas [C]

Setting. a_ = 2^{1/4}, c_ = sqrt2. mcc = L0 has basis B0 = (a_,0,0), (0,a_,0), (a_/2,a_/2,c_/2) (rows), covolume one.
Minimal vectors of L0: (+-a_/2, +-a_/2, +-c_/2), squared norm sqrt2/4 + sqrt2/4 + 1/2 = N0, 8 vectors; next shells
have squared norm sqrt2 (4 vectors) and 2 (2 vectors) (checked in Arb on a box of indices, arbcommon.mcc_norms).
L0* = M L0 with M = (1/sqrt2)[[1,1],[1,-1]] (+) 1, orthogonal (F9-H2 Lemma 1 [C], read). Minimal vectors of L0*:
(+-a_/sqrt2, 0, +-c_/2), (0, +-a_/sqrt2, +-c_/2). Let y_1..y_4 be one minimal vector of L0 per +- pair and
y_5..y_8 the same for L0*.
For S symmetric traceless put L(S) = exp(S/2) L0, so L(S)* = exp(-S/2) L0*. Coordinates
T = S11 + S22 = -S33, D = S11 - S22, u = S12, v = S13, w = S23. sigma = operator norm of S,
h(s) = e^s - 1 - s, phi(s) = h(s)/s^2 (increasing in s on R, since phi(s) = int_0^1 (1-r) e^{rs} dr).

**Lemma 1 (charts).** Let G be the Gram matrix of a basis of a covolume-one lattice L and B0' = U B0 a basis of
L0 (U in GL3(Z)). Then L is isometric to L(S) with S = log(C G C^T), C = B0'^{-1}.
Proof. With rows as vectors, L = L0 A for A = C B, B the basis of L. A A^T = C G C^T =: P is positive definite of
determinant one; A = P^{1/2} Q with Q orthogonal, and L0 P^{1/2} = L(log P). QED.

**Lemma 2 (the 8 forms; strict cone).** Put x_k(S) = -y_k^T S y_k (k <= 4), x_k(S) = +y_k^T S y_k (k >= 5), and
p = (2 - sqrt2)/4, r = sqrt2/2, q = 2^{-1/4}. Then
  primal: x = pT + e1 r u + e2 q v + e3 q w, (e1,e2,e3) in {(-,+,+), (+,+,-), (+,-,+), (-,-,-)};
  dual:   x = -pT + (sqrt2/4) D +- 2^{1/4} v,   x = -pT - (sqrt2/4) D +- 2^{1/4} w.
(a) sum_k x_k = 0. (b) If x_k(S) <= 0 for all k then S = 0.
Proof. Direct expansion: for y = (s1 a_/2, s2 a_/2, c_/2), y^T S y = (sqrt2/4)(S11 + S22) + S33/2 + s1 s2 (sqrt2/2) u
+ s1 2^{-1/4} v + s2 2^{-1/4} w and (sqrt2/4) T - T/2 = -pT; for z = (s a_/sqrt2, 0, c_/2), z^T S z = (sqrt2/2) S11
- T/2 + s 2^{1/4} v = -pT + (sqrt2/4) D + s 2^{1/4} v; the last pair is the same with x and y exchanged. (a) is read
off. (b) By (a) all x_k vanish. The dual forms give v = w = 0 and -pT +- (sqrt2/4) D = 0, so T = D = 0; the primal
forms then give u = 0. QED. (Arb check of (a) and of the table: cert_near.py.)
In the scaled chart z = (tau, d, alpha, beta, gamma) = t0 (pT, (sqrt2/4) D, r u, q v, q w) the forms X_k = t0 x_k are
tau + e1 alpha + e2 beta + e3 gamma and -tau + d +- sqrt2 beta, -tau - d +- sqrt2 gamma.
Consequence: min(N, N*) has a strict conical maximum at mcc, in all 5 directions (the kill criterion of H4 asks
exactly this). Quantitatively E_k(S) >= x_k(S) - phi(sigma) |S y_k|^2 (Lemma 3), and max_k x_k(S) > 0 for S != 0.

**Lemma 3 (energy inequality near mcc).** With E_k(S) = N0 - (squared norm of exp(S/2) y_k, resp. exp(-S/2) y_k)
and T~(a) = 2 sum_{y in L0, |y|^2 > N0} |y|^2 e^{-t(|y|^2 - N0)}:
  (i)  E_k(S) >= x_k(S) - phi(sigma) |S y_k|^2;
  (ii) V_a(L(S)) - V_a(L0) >= 2 e^{-t N0} [ sum_{k=1..8} e^{t E_k(S)} - 8 - t h(sigma) T~(a) / 2 ].
Proof. (i) e^s <= 1 + s + phi(sigma) s^2 for |s| <= sigma, so exp(+-S) <= I +- S + phi(sigma) S^2 as quadratic
forms. (ii) Split both theta sums into shells. The first shell (16 vectors) gives 2 e^{-t N0} (sum_k e^{t E_k} - 8).
For a shell of squared norm rho > N0, with vectors y in L0 and z in L0*, e^{-x} >= 1 - x gives
  sum_y [e^{-t y^T e^S y} - e^{-t rho}] + sum_z [e^{-t z^T e^{-S} z} - e^{-t rho}]
  >= -t e^{-t rho} [ sum_y y^T (e^S - I - S) y + sum_z z^T (e^{-S} - I + S) z + tr(S (Y - Z)) ],
Y = sum_y y y^T, Z = sum_z z z^T. The shell of L0 is invariant under the sign changes and the exchange of x and y, so
Y = diag(alpha, alpha, beta); it commutes with M, and the shell of L0* is M times that of L0, so Z = M Y M^T = Y and
the trace vanishes. Since 0 <= e^{+-S} - I -+ S <= h(sigma) I, the bracket is at most 2 n_rho rho h(sigma). Summing
over the shells gives -t h(sigma) e^{-t N0} T~(a). QED.

**Lemma 4 (one a0 is enough).** Let E_1..E_m be real numbers with m <= 8 and Lam(t) = log((1/8) sum_j e^{t E_j}).
If Lam(t0) > 0 for some t0 > 0 then Lam(t) >= Lam(t0) for every t >= t0.
Proof. Lam is convex and Lam(0) = log(m/8) <= 0. For t > t0, Lam(t0) <= (1 - t0/t) Lam(0) + (t0/t) Lam(t)
<= (t0/t) Lam(t), so Lam(t) >= (t/t0) Lam(t0) >= Lam(t0). QED.

**Lemma 5 (near criterion).** Let t0 = pi a0 > 5 and S != 0. If
   (N)  (1/8) sum_k exp(t0 [x_k(S) - phi_b |S y_k|^2]) > 1 + t0 phi_b T~(a0) ||S||_F^2 / 16
for some phi_b >= phi(sigma), then V_a(L(S)) > V_a(L0) for every a >= a0.
Proof. By Lemma 3(i) the left side is at most Gam(t0) := (1/8) sum_k e^{t0 E_k}, and h(sigma) = phi(sigma) sigma^2
<= phi_b ||S||_F^2, so Gam(t0) > 1 + t0 h(sigma) T~(a0)/16 >= 1. By Lemma 4, Gam(t) >= Gam(t0) for t >= t0. Each term of
t T~(a) is t e^{-t g} times a constant with g >= sqrt2 - N0 > 0.207, decreasing for t > 4.83. So
Gam(t) > 1 + t h(sigma) T~(a)/16 for all t >= t0 and Lemma 3(ii) concludes. QED.

**Lemma 6 (centre).** Let 0 < xi < 1 and suppose max_k |X_k(z)| <= xi, z != 0. Then |tau|, |alpha|, |beta|, |gamma| <= xi and
|d| <= 2 xi (tau, alpha, beta, gamma are averages of the primal X_k with signs; d = tau + (X_5 + X_6)/2). Let phi_b bound phi(sigma) on
this set, psi_max bound psi_k := (phi_b/t0) t0^2 |S y_k|^2 on it, rho_max = (4 + sqrt2)/(3 - 2 sqrt2),
kappa_F = (3/2)/(3 - 2 sqrt2), c_l = T~(a0)/(16 t0). If
   1/2 - (xi + psi_max)/6 - (phi_b rho_max/t0) [1 + xi + (xi + psi_max)(2 xi + psi_max)/6] - 8 c_l phi_b kappa_F > 0
then (N) holds at S.
Proof. f_k = X_k - psi_k. From e^f >= 1 + f + f^2/2 + f^3/6 (all real f), sum X_k = 0, |f_k| <= xi + psi_max:
8 (LHS of (N) - 1) >= -sum psi_k + (1/2) sum X_k^2 - xi sum psi_k - ((xi + psi_max)/6) [sum X_k^2 + (2 xi + psi_max) sum psi_k].
Now sum_k X_k^2 = t0^2 Q1(S), sum_k psi_k = phi_b t0 Q2(S), with
Q1 = (3 - 2 sqrt2) T^2 + D^2/2 + 2 u^2 + 4 sqrt2 (v^2 + w^2) (from Lemma 2) and
Q2 = sum_k |S y_k|^2 = tr(S^2 diag(2 sqrt2, 2 sqrt2, 4)) = (4 + sqrt2) T^2 + sqrt2 D^2 + 4 sqrt2 u^2 + (4 + 2 sqrt2)(v^2 + w^2),
so Q2 <= rho_max Q1 (the largest ratio is the T one: the Bain direction) and
||S||_F^2 = (3/2) T^2 + D^2/2 + 2u^2 + 2v^2 + 2w^2 <= kappa_F Q1. Insert and use Q1 > 0. QED.
(The Bain ratio rho_max = 31.556 is the first-shell version of the spinodal: t > rho_max, a > 10.045; F9-H2 has
a_h = 9.861 with all shells.)

**Lemma 7 (far criterion).** Let L have covolume one and let J be a set of at most 8 distinct +- pairs of non-zero
vectors, each in L or in L*, with squared norms q_j. If (1/8) sum_J e^{t0 (N0 - q_j)} > 1 + eps(a0), where
eps(a) = sum_{y in L0, |y|^2 > N0} e^{-t(|y|^2 - N0)} / 8, then V_a(L) > V_a(L0) for every a >= a0.
Proof. V_a(L) >= 2 sum_J e^{-t q_j}, V_a(L0) = 16 e^{-t N0} (1 + eps(a)), eps is decreasing in a, and Lemma 4. QED.
Special case J = {shortest vector}: N(L) < N0 - gamma0, gamma0 = log(8 (1 + eps(a0)))/t0, suffices.

**Lemma 8 (a box of Gram matrices inside a chart).** Let G be symmetric with g11 = 1, C as in Lemma 1,
K = N0 C G C^T - I and k = ||K||_F < 1. Then the S of Lemma 1 (for the covolume-one rescaling of G) satisfies
||S - K0||_F <= k^2 / (2 (1 - k)), K0 = K - (tr K / 3) I.
Proof. C G C^T is proportional to I + K, so exp(S) = (I + K)/det(I + K)^{1/3} and S is the traceless part of
log(I + K). |log(1 + x) - x| <= x^2/(2(1 - |x|)) on the eigenvalues gives ||log(I + K) - K||_F <= k^2/(2(1 - k)), and
taking traceless parts does not increase the Frobenius norm. QED.

## 4. Certificates

Domain [L] (statements M1, M2 of F8 DOMAIN.md; not re-read for this work): every lattice has a Minkowski-reduced
basis; scaled to g11 = 1 its Gram matrix has 1 <= g22 <= g33, 2|g12| <= 1, 2|g13| <= 1, 2|g23| <= g22,
1 + g22 + 2(s1 g13 + s2 g23 + s1 s2 g12) >= 0, and g22 g33 <= (6/pi)^2 det G (Minkowski's second theorem). Signs: g12, g13 >= 0.
With g11 = 1, N(L) = (det G)^{-1/3}. If det G > Dmax := (N0 - gamma0)^{-3}, Lemma 7 applies with one vector. Otherwise
G lies in the root box g22 <= sqrt((6/pi)^2 Dmax), g33 <= (6/pi)^2 Dmax, |g23| <= g22/2 (rounded up to dyadic numbers).

Far zone [B*] (rust/far.rs): depth-first bisection of the root box. A box is closed when one of these holds for
every G in it: (1) a reduction inequality fails (no reduced form in the box); (2) Lemma 7 with the 8 smallest upper
bounds among the squared norms of 13 vectors of L (entries in {-1,0,1}) and 13 + 36 vectors of L* (entries up to 2),
norms bounded by mean-value forms and a checked lower bound of (det G)^{1/3}; (3) for one of the 48 bases B0' of mcc
made of minimal vectors, Lemma 8 puts every S of the box in the near zone |tau| <= Ztau, |d|, |alpha|, |beta|, |gamma| <= Zperp.
Coverage is by construction (a box is closed or split; the run ends with no open box).

Near zone [B] (near_bb.py produces, cert_near.py certifies in Arb): the symmetries diag(-1,1,1), diag(1,-1,1) and
the exchange of x and y preserve mcc and act by (u,v) -> (-u,-v), (u,w) -> (-u,-w), (D,v,w) -> (-D,w,v); so it is
enough to treat d, beta, gamma >= 0. The box [-Ztau, Ztau] x [0, Zperp] x [-Zperp, Zperp] x [0, Zperp]^2 is covered
exactly by leaves (the bisection tree is replayed), and on each leaf Arb certifies one of: centre (max |X_k| <= 0.2,
then Lemma 6, whose constant is evaluated in Arb), tangent bound or zeroth-order bound of the left side of (N) above
the right side, with phi_b = phi(upper bound of sigma on the leaf), sigma <= |T| + ||S_perp||_F.
Tangent bound: for z = c + h in the leaf and w_k = e^{f_k(c)}/8, e^{f_k(z)} >= e^{f_k(c)} (1 + f_k(z) - f_k(c)) and
f_k is a concave quadratic, so the left side of (N) is >= sum w_k - sum_i |g_i| delta_i - (phi_b/t0) sum_k w_k
(sum_i delta_i |M_ki|)^2, g the gradient of sum_k w_k f_k at c.

| a0 | near zone (Ztau x Zperp) | near certificate [B] | far certificate [B*] | status |
|---|---|---|---|---|
| 24 | 3 x 4 (tau_FCC = 2.55 is inside) | 8520 leaves (35 centre, 6167 tangent, 2318 zeroth order), 0 failures, coverage exact, centre margin 0.2035 | 4 805 911 boxes, leaves 412 683 infeasible + 1 854 765 far + 135 508 near-chart, 0 open, smallest split width 1.46e-3 | **PASSED** |
| 20 | 2.25 x 4 (tau_FCC = 2.13 is inside) | 7423 leaves, 0 failures, coverage exact, centre margin 0.1500 | stopped by the CPU cap (420 s) | no verdict |

Constants (Arb, tails enclosed): eps(24) <= 8.2651689e-8 (the Rust run uses 8.27e-8), T~(24) <= 1.8701943e-6;
eps(20) <= 1.1156761e-6, T~(20) <= 2.5244868e-5. Root box at a0 = 24: gamma0 <= 0.02757945, Dmax <= 0.60936285,
g22 <= 1.5, g33 <= 2.234375, |g23| <= 0.75.

## 5. Why H1(a) follows
In the far zone, (1/8) sum over at most 8 terms of e^{t0 (N0 - q_j)} > 1 forces some q_j < N0; in the near zone,
(N) forces some E_k > 0 for S != 0; outside the root box N(L) < N0 - gamma0. So min(N(L), N(L*)) < N0 unless L = mcc.
Known before (not re-derived, see LIT_REVIEW_2026-12/REPORT.md): Conway-Sloane give mcc as the densest isodual
lattice; Berge-Martinet give N(L) N(L*) <= 3/2 (so min <= 1.2247). The statement for all lattices at the value N0 was
"not found" in the review; not found is not new.

## 6. What is NOT shown
- Nothing for a_c = 10.7445 < a < 24 (a = 16 is the producer report of F11-C, unverified, by a different method).
- Only lattices: no periodic configuration with several points per cell, no universal optimality statement.
- Only u = 1 (the self-dual f_a). The mirror statement for u != 1 was not attempted (as registered).
- The far zone is NOT Arb-certified: outward-rounded float64 intervals in Rust (same scheme as F11 interval.rs: round to
  nearest, widen by one ulp; exp bounded below by (1 + x/2^20)^(2^20); cube roots checked by cubing). The only libm value
  used without a check is one logarithm in gamma0 (multiplied by 1 + 1e-15 and rounded up). Arb re-checked a random
  sample of the leaves only (20 000 leaves at a0 = 24, drawn from the 1-in-50 sample of 48 059: 0 failures). The full list of leaves is not stored (only 1 in 50).
- Minkowski reduction and Minkowski's second theorem are cited, not re-proved or re-read.
- No independent verifier has run. No Lean. No novelty claim.
- The cone constant max_k x_k(S) >= p ||S||_op (float vertex enumeration, it01) is [X] and is not used in the proof.
- check_lemmas.py is a float sanity check only; the label "near-mcc" of its last printed column is wrong (generic lattices).
- 24 is not optimal: the method needs the near zone to contain FCC and BCC and the 8-vector polynomial bound to
  hold there; at a0 = 16 the near zone did not close (it02).

## 7. Reproduction
PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python ; ARB=/mnt/data/xdev-cache/venv-arb/bin/python ; cd to this directory.
# near zone, a0 = 24 (1 s + 20 s)
taskset -c 2,3 nice -n 10 $PY -I near_bb.py 24 3 4 0.2 near_a24.npz 3e6
$PY -I export_leaves.py near_a24.npz near_a24.txt
taskset -c 2,3 nice -n 10 $ARB -I cert_near.py near_a24.txt            # -> it04_cert_near_a24_output.txt
# far zone, a0 = 24 (about 6.5 min CPU); 8.27e-8 is an upper bound of eps(24) printed by cert_near.py
rustc -O -C target-cpu=native rust/far.rs -o rust/far
taskset -c 2,3 nice -n 10 ./rust/far 24 3 4 8.27e-8 3e7 far_a24_sample.bin 50    # -> it05_far_a24_output.txt
# Arb audit of sampled far leaves (30 s)
$PY -I bin2txt.py far_a24_sample.bin far_a24_sample.txt 24 3 4
taskset -c 2,3 nice -n 10 $ARB -I audit_far.py far_a24_sample.txt 20000  # -> it07_audit_far_a24_output.txt
# float checks and probes
$PY -I it01_constants.py ; $PY -I check_lemmas.py ; $PY -I probe_near.py 24 3 4
# a0 = 20 attempt: near_bb.py 20 2.25 4 0.2 near_a20.npz ; cert_near.py near_a20.txt ; ./rust/far 20 2.25 4 1.1157e-6 9e6 (not finished)
Files: common.py, arbcommon.py (definitions), near_bb.py, cert_near.py, rust/far.rs, audit_far.py, bin2txt.py,
export_leaves.py, probe_near.py, probe_far.py (float probes), far_bb.py and cert_far.py (numpy producer and
machine-interval checker of it03; superseded by rust/far.rs, cert_far.py was never run), it*_output.txt, LOG.md.
