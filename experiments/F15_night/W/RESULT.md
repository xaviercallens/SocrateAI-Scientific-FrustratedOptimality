# F15-W RESULT: the window (a_c, 10.79296875] of C3-sharp (2026-12-15, producer report)

Producer report. **Not independently verified** (PREREG: producer != verifier). Tiers: [A] Lean, [B] Arb certified,
[B*] float64 outward-rounded intervals in Rust, [C] hand proof, [L] cited, [X] floating point. No novelty claim.

Notation of F12-H4 / F13-T1: V_a(L) = (theta_L(a) - 1) + (theta_{L*}(a) - 1) for a covolume-one lattice L of R^3,
Phi_a = log V_a, mcc = BCT(sqrt2, 2), Phi*(a) = Phi_a(mcc). a_c = 10.74452094275914230... is the F9-H2 crossing
(bracket of width 7.3e-41). alo = 11813725711446 / 2^40 = 10.744520942758754 = a_c - 3.9e-13 (a dyadic float below a_c).

## 1. Statement obtained

**Theorem W.** For every a in (a_c, 10.79296875] and every lattice L of R^3 of covolume one, V_a(L) >= V_a(mcc),
with equality only if L is isometric to mcc.

With F13-T1 (a in [10.79296875, 24], verified accept_with_notes) and F12-H4 (a >= 24, verified), and by the duality
f_{1/a} = a^{3/2} f_a: **mcc is the unique lattice ground state of f_a for every a > a_c and every a < 1/a_c.** With
F9-H2 Theorem B (for 1 <= a < a_c, FCC and BCC have lower energy than mcc) this makes C3-sharp two-sided at the
lattice level: mcc stops being the lattice ground state exactly at a_c. Nothing is stated at a = a_c itself, and
nothing about which lattice is the ground state below a_c.

**Metric (PREREG):** measure of the certified part of the window = **0.0484478072 = all of (a_c, 10.79296875]**
(target met). Fallback metric (reached first, run fb1): a_1 = 10.759765625.

Tiers: [B*] the branch and bound W3 (float64 intervals, as T1) + [B] W1, W2s certificate, W4 + [C] Lemma W2s, the
chart lemma, T1 lemmas R, A1-A4, H4 lemmas 1, 4-6, 8 + [L] Minkowski reduction. Kill (a certified lattice below mcc in
the window): **not triggered**.

## 2. The special argument at the threshold (W1-W4)

The obstruction (T1): at a = a_c the energies of BCC, FCC and mcc are equal, so near the BCC and FCC chart points the
margin Phi_a - Phi*(a) tends to 0 and no uniform branch and bound closes there. The argument splits the reduced
domain into four kinds of leaves, all valid on the whole interval A = [alo, 10.79296875] (which contains the window):

- **W1 [B]** (F9-H2 Theorem B, verified; re-checked here with own Arb code, w1/w1_check.py): D(a) = T_a(BCC) - T_a(mcc)
  is < 0 at the lower end and > 0 at the upper end of the a_c bracket, and D' > 0 on [lo, 10.79296875] (40 pieces).
  So g(a) = log V_a(BCC) - log V_a(mcc) > 0 for every a in (a_c, 10.79296875]. Values: g(alo) = -9.64e-15,
  g(10.76) = 3.850e-4, g(10.79296875) = 1.2091e-3. (The PREREG wording "g' > 0" is replaced by "D' > 0"; the
  conclusion about the sign of g is the same.)
- **W2 [C + B]** (Lemma W2s below, w2/w2s_basin.py): for every a in A and every S symmetric traceless with
  ||S||_F <= sigma0 = 1/128, V_a(BCC e^{S/2}) >= V_a(BCC). By V_a(L) = V_a(L*) and FCC* = BCC (up to rotation,
  F9-H2 Lemma 1), also V_a(FCC e^{S/2}) >= V_a(FCC) = V_a(BCC). With W1: V_a(L) > V_a(mcc) on these balls for
  every a in (a_c, 10.79296875].
- **W3 [B*]** (branch and bound, frustopt_w/, the T1 certifier with two new leaf types): every reduced box is
  infeasible, closed (Phi_a > Phi*(a) for all a in A, T1 lemmas A2-A4, with optional bisection of A), in the mcc near
  zone (W4), or inside one of the 7 S-balls (W2) through a chart test (H4 Lemmas 1 and 8 with C = B_rep^{-1} for the
  1 BCC and 6 FCC reduced chart points).
- **W4 [B]** (it01): the H4 near zone |tau| <= 0.4, |d|, |alpha|, |beta|, |gamma| <= 1 around mcc, certified in Arb at
  a0 = 10.744140625 < a_c (5179 leaves, 0 failures, exact coverage, centre margin 0.00342). By H4 Lemmas 4-6 it holds
  for every a >= a0, so on the whole window.

### Lemma W2s [C] (the certificate of its hypothesis is [B])
Setting. L0 = BCC with basis rows B0 = (s,0,0), (0,s,0), (s/2,s/2,s/2), s = 2^{1/3}. For S in Sym_0 (symmetric,
traceless), L(S) = L0 e^{S/2} (row vectors) and L(S)* = L0* e^{-S/2}. For a +- pair v, y in L0 (primal) or L0* (dual),
q_v(S) = y^T e^{S} y or y^T e^{-S} y is the squared norm of the matching vector of L(S) or L(S)*, and
F(S) = log V_a(L(S)) = log sum_v 2 e^{-pi a q_v(S)}. Let s_F = ||S||_F <= sigma0 < 1, sigma = ||S||_op <= s_F.
Weights at S = 0: w_v = 2 e^{-pi a q_v(0)} / Z. S0 = a finite set of pairs (here the 10 pairs of the first shells,
|y|^2 <= qmin + 0.2), W = sum_{S0} w_v <= 1, Mbar = sum_{all v} w_v y y^T, l_v(S) = +-y^T S y (+ primal, - dual),
Cw = the 5x5 matrix of S -> sum_{v in S0} w_v (l_v(S) - lbar(S))^2 in an orthonormal basis of Sym_0 (lbar the
w-mean over S0).
Claim. With span = 2 pi a max_{S0} |y|^2 (e^{sigma0} - 1), tau' = e^{span/2} sum_{v not in S0} 2 e^{-pi a |y|^2 e^{-sigma0}} / Z,
x = span + log(1 + tau'), rho = 2 (x - 1 + e^{-x}) / x^2 and any eta in (0, 1):
  F(S) - F(0) >= (s_F^2 / 2) [ pi^2 a^2 rho ( (1 - eta) lambda_min(Cw) - (1/eta - 1) W max_{S0}|y|^4 sigma0^2 (1/2 + sigma0 e^{sigma0}/6)^2 )
                               - pi a ||Mbar||_op - pi a tr(Mbar) sigma0 e^{sigma0} / 3 ].
Proof. (i) Psi(P1, P2) = log sum_v 2 exp(-pi a <y y^T, P_side>) is convex on pairs of positive definite matrices
(log-sum-exp of linear forms) and F(S) = Psi(e^S, e^{-S}). On the segment P(t) = (I + t Delta1, I + t Delta2),
Delta1 = e^S - I, Delta2 = e^{-S} - I (positive definite for t in [0, 1]), with delta_v = q_v(S) - q_v(0):
F(S) - F(0) = -pi a sum_v w_v delta_v + int_0^1 (1 - t) pi^2 a^2 Var_{w(t)}(delta) dt, w(t) the normalised weights at P(t).
(ii) First-order term. delta_v = l_v(S) + (1/2) y^T S^2 y + y^T R_+- y with ||R_+-||_op <= e^sigma - 1 - sigma - sigma^2/2
<= sigma^3 e^sigma / 6. sum_v w_v l_v(S) is the derivative of F at 0 in the direction S; it is 0 because BCC is a
critical point for every a: the gradient is a traceless symmetric matrix fixed by conjugation with the cubic point
group of BCC, so it is a multiple of I, so it is 0 (the argument of F9-H2 Theorem A step 2, with the group O_h; for
FCC the same). Hence -pi a sum w delta >= -(pi a / 2) ||Mbar||_op s_F^2 - pi a tr(Mbar) sigma^3 e^sigma / 6.
(iii) Second-order term. Var_{w(t)}(delta) >= sum_{v in S0} w_v(t) (delta_v - mu_t)^2 >= min_{S0}(w_v(t)/w_v) *
sum_{S0} w_v (delta_v - mu_t)^2 >= min_{S0}(w_v(t)/w_v) * W Var_{S0}(delta). With s_v = pi a delta_v,
w_v(t)/w_v = e^{-t s_v} Z(0)/Z(t), and Z(t) <= Z(0)^{1-t} Z(1)^t (log-convexity of Z on the segment), Z(1)/Z(0) =
sum_v w_v e^{-s_v} <= e^{-min_{S0} s}(1 + tau'), using |s_v| <= span/2 on S0 and q_v(S) >= |y|^2 e^{-sigma} off S0.
So w_v(t)/w_v >= e^{-t x} and int_0^1 (1 - t) e^{-t x} dt = rho / 2.
(iv) Var_{S0}(l + E) >= (1 - eta) Var(l) - (1/eta - 1) max E_v^2 ((u + e)^2 >= (1-eta) u^2 - (1/eta - 1) e^2),
|E_v| = |y^T (e^{+-S} - I -+ S) y| <= |y|^2 (sigma^2/2 + sigma^3 e^sigma/6), and W Var_{S0}(l) = S^T Cw S >=
lambda_min(Cw) s_F^2. Collect, divide by s_F^2, use sigma <= s_F <= sigma0. QED.
Certificate (it06): the bracket is certified > 0 in Arb (200 bits, sums over |z|_inf <= 4 with a tail bound, a in
8 pieces covering A, Weyl + LDL of the exact midpoint matrix) for sigma0 = 1/128: smallest pivot 0.163 (eta = 1/16,
rho = 0.81, span 0.67). sigma0 = 1/256 also passes (pivot 1.0); 3/256 fails (rho 0.735 is too small).
Audit (it08, own direct lattice sums): 2000 random S with ||S||_F <= 1/128, random a in A: 0 failures, smallest
certified (F(S) - F(0)) / ||S||_F^2 = 3.53.

Chart test in W3 (H4 Lemmas 1 and 8): for a reduced Gram matrix G (det 1) and a basis B_rep of BCC or FCC with
Gram matrix the chart point, C = B_rep^{-1}, K = C G C^T - I, k = ||K||_F < 1: L is isometric to L_rep e^{S/2} with
S = log(I + K) (traceless since det(I + K) = 1) and ||S||_F <= k + k^2 / (2(1 - k)). A box is an S-ball leaf if this
bound is <= sigma0 for every G of the box (interval arithmetic). Unit test: C G_rep C^T = I at the 7 chart points.

## 3. Certificates and runs

| run | A | boxes | closed | of which a-bisected | infeasible | near zone | S-ball | failed | open | covered | CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W3 (runs/w3.*) | [alo, 10.79296875] | 1 108 983 | 311 248 | 1 675 | 224 352 | 8 235 | 10 657 | 0 | 0 | 2^61/2^61 | 1405 |
| fb1 (runs/fb1.*, superseded) | [10.759765625, 10.79296875] | 891 211 | 254 920 | - | 182 495 | 8 191 | - | 0 | 0 | 2^56/2^56 | 1494 |

Root box by T1 Lemma R: g11 >= 1.14453125 (forms with smaller g11 have Phi_a > Phi*(a) on A). The near certificate
(a0 = 10.744140625 <= alo) and the W2s certificate (on exactly [alo, 10.79296875]) cover A. fb1 died once (the
binary was rebuilt under it) and was resumed from its own checkpoint; W3 ran in one piece.

## 4. Controls and audits
- Reproduction of the refactored certifier (all new options off): T1 interval [16, 16.25] gives exactly T1's counts
  (203 289 / 54 748 / 42 236 / 4 661, it09).
- W2s audit by direct lattice sums: 2000 points, 0 failures (it08).
- W1 re-derived with own code (it04).
- Probes and the discarded p-chart route (it02, it03, it05): the uniform tangent test has no covariance curvature, so a
  basin of size ~5e-4 is too small; the S-chart lemma with an exact second-order expansion gives a ball 16x larger.
- Arb audit of W3 (audit/audit_t1.py, the T1 audit code, own Arb evaluation): 1500 sampled closed boxes x 4 points,
  a random in A: 0 violations, smallest margin 1.38e-4 (it10). S-ball and near-zone leaves are not sampled by this
  audit (they rest on the W2s and W4 certificates).

## 5. What is NOT shown
- The branch and bound (W3) is [B*]: float64 outward-rounded intervals (frustopt interval.rs, as in T1); Arb sees
  only samples of its leaves. The hardening track H of F15 is about exactly this kind of certificate.
- Lemma R, A1-A4 (T1, verified there) and Lemma W2s have no independent verifier yet (W2s is new here).
- The S-ball chart test inside W3 is [B*] (float64 intervals); the S-ball leaves and near-zone leaves were not
  re-sampled in Arb. The duality step "FCC ball from the BCC ball" is [C].
- w2/w2_basin.py (p-chart basins, it05) is not used by the final proof.
- Minkowski reduction and Minkowski's second theorem are cited [L].
- Non-lattice configurations, u != 1, other dimensions: nothing.
- No Lean formalisation.

## 6. Reproduction (from this directory; cores 2,3; single thread)
    ulimit -v 4000000
    cd frustopt_w && CARGO_TARGET_DIR=../scratch/target taskset -c 2,3 nice -n 10 cargo build --release --bin cert_a -j 1
    CARGO_TARGET_DIR=../scratch/target taskset -c 2,3 nice -n 10 cargo test --release --lib -j 1 -- --test-threads=1   # 26/26
    cd ..
    ARB=/mnt/data/xdev-cache/venv-arb/bin/python ; PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python
    # W4 near zone at a0 = 10.744140625 (it01)
    cd near && taskset -c 2,3 nice -n 10 $PY -I near_bb.py 10.744140625 0.4 1.0 0.04 near_a10p744.npz
    $PY -I export_leaves.py near_a10p744.npz near_a10p744.txt && taskset -c 2,3 nice -n 10 $ARB -I cert_near.py near_a10p744.txt; cd ..
    # W1 (it04)
    taskset -c 2,3 nice -n 10 $ARB -I w1/w1_check.py
    # W2s (it06) and its audit (it08)
    taskset -c 2,3 nice -n 10 $ARB -I w2/w2s_basin.py 1 128 11813725711446 1099511627776 11052 1024 8
    taskset -c 2,3 nice -n 10 $ARB -I w2/audit_w2s.py 2000 7 1 128
    # W3 (detached, checkpointed): runs/w3.sh  -> runs/w3.line, runs/w3.err, runs/w3.json
    # fallback interval (fb1): runs/fb1.sh
    # control it09: scratch/target/release/cert_a run alo=16 ahi=16.25 near=10.79296875,0.4,1,0.04 nolocal=1 threads=1
