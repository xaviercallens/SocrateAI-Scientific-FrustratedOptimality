# F15 / D result: dimension 5, is Bavard's isodual Lambda_5 the global maximiser of min(N(L), N(L*))?

Producer report, 2026-12-15 (night). Prereg: ../PREREG.md section D (goal, route, metric, kill unchanged).
Log: LOG.md (11 iterations, it01-it11). Not yet verified by an independent agent. No novelty claim.
Tiers: [A] Lean, [B] Arb or exact rational certificate, [C] hand proof, [L] cited, [X] floating point.
Notation: L of covolume one in R^5, Q = Gram(L), P = Q^{-1} = Gram(L*) in the dual basis,
N = squared minimum, m(L) = min(N(L), N(L*)). M_5 = max m. Lambda_5 = Bavard's lattice (arXiv:1411.2142 eq. 53).

## Metric (prereg): certified upper bound U5 on M_5. Target 7/5, baseline sqrt2.

**U5 = sqrt2 = 1.41421356 (not lowered).** What changed is its tier: the baseline was cited from a secondary
source; it is now re-derived here, [B exact + C + L] (Theorem 1). The gap 7/5 <= M_5 <= sqrt2 (0.0142) stays open.

## Kill status
Kill (a lattice with m > 7/5 + 1e-9, certified exactly): **NOT triggered.** No candidate above 7/5 was found
(it08 + it11: 300 starts in the A5^3 cone, 100 completed starts in the D5 cone, all < 7/5 + 1e-9)..

## Statements

**Theorem 1 (product bound, own proof) [B + C + L].** For every lattice L in R^5: N(L) N(L*) <= 2
(normalisation-free form), hence m(L) <= sqrt2. If the Gram matrix of L or of L* lies, up to GL_5(Z), in the
Voronoi cone of the perfect form A5, then N(L) N(L*) <= 5/3 and m(L) <= sqrt(5/3) = 1.290994.
Proof. (i) Dyadic lemma [C]: if P = sum_i lam_i v_i v_i^T with lam_i >= 0, v_i in Z^5 \ 0, then
5 = tr(QP) = sum lam_i v_i^T Q v_i >= N(Q) sum lam_i, so N(L) <= 5 / sum lam_i (det Q = 1).
(ii) Voronoi [L] (Voronoi 1908; Martinet, Perfect Lattices, 2003): every positive definite P is GL_5(Z)-equivalent
to a form in the cone C(Pi) = cone{v v^T : v in S(Pi)} of a perfect form Pi; in dimension 5 the perfect forms are
D5, A5^3, A5 up to similarity [L] (Korkine-Zolotarev). All quantities are GL_5(Z)-invariant.
(iii) Exact LP certificates [B] (it05_cone_cert.py, it05_output.txt): integer vectors w_j and rational weights
mu_j >= 0, sum mu_j = 1, with sum_j mu_j (w_j . v_i)^2 <= c(Pi) for every generator v_i, where
c(D5) = 2/5, c(A5^3) = 2/5, c(A5) = 1/3 (exact Fractions). Then N(P) <= sum mu_j w_j^T P w_j <= c(Pi) sum lam_i.
(iv) With (i), in normalised form N(L) N(L*) <= 5 c(Pi), and m <= sqrt(N N*). QED.
Controls: the same code gives N N* <= 3/2 in d = 3 and <= 2 in d = 4, the known Berge-Martinet values
gamma'_3^2 = 3/2, gamma'_4^2 = 2 [L]. In d = 5 the value gamma'_5 = sqrt2 is due to Poor-Yuen 2006 (abstract read
only; the "dyadic trace on the perfect core" there is very probably the same argument) and was a conjecture of
Berge-Martinet before (Berge, JTNB 12 (2000) 281-299, read online).

**Lemma B (balance at a maximiser) [C + L + B].** Every local maximiser L of m has N(L) = N(L*).
Proof. If N(L) < N(L*), then m = N near L, so L is a local maximum of the Hermite invariant. A non-perfect lattice is
never such a local maximum (standard Voronoi argument [C]: a direction H with v^T H v = 0 on all minimal vectors
either decreases det to first order or, if tr(PH) = 0, to second order by strict concavity of log det). So L is
perfect, i.e. similar to D5, A5 or A5^3 [L]. For these three, normalised N > normalised N* exactly (it09, [B]:
D5 1.5157 > 1.3195, A5 1.3977 > 1.1925, A5^3 1.4460 > 1.3832): contradiction. If N(L*) < N(L), apply the same to
L* (perfect, so N(L*) > N(L**) = N(L)): contradiction. QED.

**Lemma L (explicit neighbourhood of Lambda_5) [B + C].** Let Q0 = Gram of Lambda^c_5 (Bavard eq. 53, third form,
equivalent to Lambda_5), P0 = Q0^{-1}. For every H in Sym(5) with tr(P0 H) = 0 and 0 < |H|_F < r = 1.0083e-3,
m(Q0 + H) < 7/5 (m in scale-free form). Every lattice near Lambda_5 is, up to scale, Q0 + H for one such H.
Certificate (it07_local.py, it07_output.txt; exact Fractions + Arb 200 bits): N = N* = 7/5, 10 + 10 pairs; exact
identity sum_v v v^T = sum_w (P0 w)(P0 w)^T, so the 20 first-order functionals l_k sum to 0; the map
H -> (l_k(H), tr(P0 H)) has sigma_min >= 0.21335 (certified LDL^T); hence on the slice min_k l_k(H) <= -c |H|_F,
c = sigma_min / sqrt(722) >= 0.0079402 (|x|_2^2 <= |x|_1 |x|_inf <= 38 eps * 19 eps when sum x = 0, x >= -eps).
Second-order remainders: log det(Q0+H) in [-||P0||^2 h^2, 0], ||P0|| <= 2.6180340;
w^T (Q0+H)^{-1} w <= w^T P0 w - (P0w)^T H (P0w) + |P0 w|^2 h^2 / (lambda_min(Q0) - h), |P0 w|^2 <= 3,
lambda_min(Q0) >= 0.381966. The binding radius is c lambda_min/(rho + c) = 1.0083e-3.
This turns the strict local maximum of F13-T2 VERIFY V2 ([B]+[C], no radius) into a quantitative statement.
The constant c is crude (a factor of order 10 is probably lost); the radius is small.

**Reduction R (where a counterexample must live) [B + C + L].** If m(L) >= U then Gram(L*) is GL_5(Z)-equivalent
to P(lam) = sum lam_i v_i v_i^T, lam in the simplex, with N(P(lam)) >= U^2/5, in the D5 or the A5^3 cone
(the A5 cone is excluded for U > 1.29099 by Theorem 1). For U = 7/5 this is the explicit polytope
F_0.392 = {lam : v^T P(lam) v >= 0.392 for all v}. The same holds for Gram(L) (duality).

## Evidence [X]
- it06: on the face F_0.4 (where N N* <= 2 can be tight) the true m is at most 1.3889 in 3 190 sampled points
  (D5 face of affine dim 10, A5^3 face of dim 5). So the sqrt2 bound is far from tight on its own tight face.
- it08 (targeted search inside the cones of Reduction R, starts in F_0.392, ascent restricted to the cone):
  A5^3 cone, 300 starts: max 1.400000000000 (101 starts; end-point has the shells of Lambda_5 for L and L*),
  then 1.389362 (190), 1.342602 (4), lower. D5 cone: 100 completed starts (17 skipped by the enumeration guard; the
  run crashed at start 117, see LOG it10): max 1.390907, 1.390388, 1.389362, 1.366923, ...; none at or above 7/5.
- it11: the two new D5-cone values 1.390907 and 1.390388 are artefacts of the cone restriction: a free ascent on
  Sym(5) from them reaches 7/5 with the shells of Lambda_5. So all searches end at or below Lambda_5.
  This is [X]: a finite multistart, not a proof. It is targeted at the region Reduction R proves necessary.
- it01: the Poisson / sign-uncertainty LP bound (Cohn-Elkies type, with both L and L* constraints) gives only
  1.591 in d = 5 (1.304 in d = 3): useless here.
- it03/it04: the dyadic bound with the determinant kept (convex and exact versions) still gives sqrt2 in d = 5
  (sqrt(3/2) in d = 3 instead of the true 1.2071): the loss is in the step N(L) <= 5/omega(P), which is an equality
  only for eutactic L.

## What is NOT shown
- M_5 = 7/5 is NOT proved. M_5 = Lambda_5 (uniqueness) is NOT proved. The certified interval is [7/5, sqrt2].
- No certified branch and bound was run. The only remaining route seen tonight is a B&B on the thin polytopes
  F_kappa of Reduction R (14-dimensional, thin in 4 resp. 9 directions), with Lemma L to cut out Lambda_5 and a
  similar lemma for the 1.389362 local maximum. Rough estimate: > 1e8 interval boxes at margin 0.01 with zeroth-order
  bounds; first-order (Taylor) bounds might bring this down. Not attempted.
- Lemma L is local only (radius 1.0e-3 in Frobenius norm of the Lambda^c_5 Gram matrix).
- Literature: Poor-Yuen 2006 read as abstract only (paywalled); its value of gamma'_5 is not stated in the abstract.
  Bergé 2000 read online (text extracted to /tmp, not stored in the repo). Bavard 2014 pp. 1-4, 42-54 read online.
  No paper determining max min(N, N*) in dimension 5 was found; gamma_5^isod = mu_{3,2} is open in Bavard 2014;
  Bergé 2000 proves mD5 (min 7/5, Conway-Sloane) is the densest isodual lattice among lattices with an automorphism
  of order 5 only. Search not exhaustive.
- Voronoi's theorem and the list of perfect forms in dimension 5 are cited [L], not re-proved.
- Nothing is in Lean.

## Reproduction (from this directory; NP = /mnt/data/xdev-cache/venv-jax-uv/bin/python -I,
AP = /mnt/data/xdev-cache/venv-arb/bin/python -I; prefix `taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`)
```
$NP it01_lp.py 3,4,5 5,9,15,21                      # [X] Poisson LP bound, ~30 s
$NP it03_dyadic.py 3                                 # [X] relaxed dyadic bound (per d; d=5 slow, run per cone)
$NP it04_dyadic_exact.py 5 6                         # [X] exact dyadic bound, ~2.5 min
$NP it05_cone_cert.py 3,4,5 > it05_output.txt        # [B] exact cone certificates, Theorem 1
$NP it06_face.py D5 0.4 ; $NP it06_face.py 'A5^3' 0.4   # [X] tight face
$AP it07_local.py 53a ; $AP it07_local.py c          # [B] Lemma L (output it07_output.txt)
$NP it08_cone_search.py 'A5^3' 300 11 > scratch/it08_A53.log      # [X] ~15 min
$NP it08_cone_search.py D5 150 12 > scratch/it08_D5.log            # [X] ~30 min (the logged run used the version
                                                                   #  before the LinAlgError fix; it crashed at 117)
$NP it08_cone_search.py D5 2 12 ; cp scratch/it08_D5_s12_best.npy scratch/it11_lam_1.390907.npy   # (start 0 alone -> 1.390388)
$NP it10_identify.py 'A5^3' ; $NP it11_polish.py scratch/it11_lam_1.390907.npy scratch/it11_lam_1.390388.npy
python3 -I it09_perfect_balance.py > it09_output.txt # [B] Lemma B input
```
