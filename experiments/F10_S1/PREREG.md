# F10 seed S1 -- PREREG (written 2026-12-15 before any code of this folder)

## Statement to certify
Fix a = 16 (> a_c = 10.7445...; H2 Observation E: mcc best in 24/24 float starts; Theorem C: Hessian of T_a at mcc
PD; Theorem D: FCC/BCC are saddles at a = 16, relative gain of mcc over FCC/BCC 0.168).
Claim S1(16): for every lattice L in R^3 of covolume one, E_16(L) >= E_16(mcc), equality iff L is mcc up to rotation.
Equivalently (E_a = T_a - 1 - a^{-3/2}, T_a(L) = theta_L(a) + theta_{L*}(a)):
   Phi(L) := log(T_16(L) - 2) >= Phi* := log(2 (theta_mcc(16) - 1)).
Working in log(T - 2) (not T) is needed: T - 2 ~ 7e-26.

## Domain (reuse F8 DOMAIN.md, Tier L citations M1, M2 + elementary consequences)
Minkowski-reduced Gram G(p), p = (g11, g22, g12, g13, g23), g33 = N/D from det G = 1, g12, g13 >= 0, conditions 1-3
of DOMAIN.md.  New analytic exclusion (replaces item 5, which is useless at a = 16): if g11 < x0 then
T - 2 >= 2 exp(-pi a g11) > 2 exp(-pi a x0) and if 2 exp(-pi a x0) > exp(Phi*_upper) (Arb check) the region needs no box.
x0 = 1.1640625 is expected to pass (float: threshold 1.1658).  Root box: g11 in [1.1640625, 1.54296875],
g22 in [g11-range lo, 1.78125] (a b^2 <= 3.65), g12, g13 in [0, 0.7734375], g23 in [-0.890625, 0.890625].
Duality halving (G <-> G^-1): NOT used (no proved computable criterion, as in DOMAIN.md H2h); recorded as not needed.

## Method
Branch and bound copied from F8 cert2.py (original untouched), single objective (no lambda):
 Phi_trunc(p) = log sum_k 2 exp(-pi a q_k(p)) over a finite set of vectors of G and of G^-1 (<= Phi(p)).
 Box test 0: interval value of Phi_trunc over the box.  Box test 2: Taylor at the dyadic centre, Lagrange remainder,
 Loewner lower bound of the Hessian (covariance lemma, now in the joint 12-dim (G, G^-1) space), rigour fixes
 F1 (Arb Gershgorin fallback) and F2 (clamped lower weights, positive total), per-level checkpoint.
 Box closed iff certified LB > Phi*_upper.
Local part: for each mcc representative p* in the root box (found by enumeration of bases of mcc, then exact
identification U^T G_mcc U = G(p*) checked in Arb), a box B(p*) of half-width r: certify (i) p* in B, (ii)
Hess Phi (TRUE function, finite sum + rigorous tail bound for |z|_inf > R) Loewner-PD on all of B (Arb),
(iii) grad Phi(p*) = 0 by Theorem A [C] (isoduality + symmetry), cross-checked by an Arb enclosure of the gradient
containing 0.  Then Phi >= Phi(p*) = Phi* on B, strict off p*.  Boxes of the B&B contained in some B(p*) are covered.

## Single metric
Uncovered volume fraction of the root box (exact dyadic bookkeeping, local boxes included only if the local test passed).
Success = 0 exactly (coverage_exact True, failed = 0) AND both controls pass AND local tests pass.

## Controls
NC (negative control, threshold above the true minimum): target Phi*_upper + 0.02, no local boxes.  A sound certifier
 must NOT complete; open boxes must be near mcc representatives (float check).  If NC completes: certifier unsound, KILL.
PF (planted fault): (a) same NC run with comparator lowered by 0.04 inside the certifier (cert2's 'fault' switch):
 it then "certifies" a false claim; the independent audit (Arb value of Phi at the mcc representative vs the claimed
 bound) must flag it.  (b) local test with p* shifted by 1e-3: the gradient-zero cross-check must fail.
 Either control not behaving as stated -> result invalid.

## Kill criteria
K1: any point (float sample of an open box, or multistart) with Phi < Phi* - 1e-9 relative that is not an mcc image
    -> claim REFUTED at a = 16 (report the lattice).
K2: local Hessian test fails for every r tried -> local part not proved (report).
K3: budget exhausted with uncovered volume > 0 -> NOT PROVED, report the metric.
K4: controls fail -> nothing is claimed.

## Budget
<= 12 iterations; <= ~60 min CPU total on cores 2,3 (taskset -c 2,3 nice -n 10, 2 workers); runs > 5 min detached
(setsid nohup) with checkpoint.  LOG.md one row per iteration; RESULT.md at the end.  No commit, push, delete.
