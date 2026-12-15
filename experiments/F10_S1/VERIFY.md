# F10_S1 -- independent adversarial verification (2026-12-15, written incrementally)

Verifier scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/verify_f10s1/ (no file of the producer modified).

## 1. Reading of PREREG / LOG / RESULT / code (static checks)

### Domain (covers all covolume-one lattices?)
- Chart G(p), g33 = N/D from det G = 1: re-derived by hand, matches forms() (N = 1 + a w^2 + b y^2 - 2xyw, D = ab - x^2).
- Inverse I = adj G (det 1): all six entries re-derived, match forms().
- Root box vs DOMAIN.md (M1, M2 Tier L): g11 <= (6/pi)^(2/3) = 1.5394 < 1.54296875; g22 <= sqrt(3.65/1.1640625) = 1.7708
  < 1.78125; g12, g13 <= g11/2 <= 0.7715 < 0.7734375; |g23| <= g22/2 <= 0.8854 < 0.890625.  All OK.
- Analytic exclusion g11 < 1.1640625: T-2 >= 2 exp(-16 pi g11) (vectors +-e1) and log 2 - 16 pi x0 = -57.818 > Phi* = -57.903. OK.
- Infeasibility tests in process(): g22 < g11, 2 g12 > g11, 2 g13 > g11, 2|g23| > g22, a b^2 > 3.65, Minkowski k=3 (four signs),
  g33 < g22 (Arb enclosure of N/D), a b c > 3.65: each is "whole box violates a necessary condition", exact dyadic/Arb comparisons. OK.
- Verdict: domain reduction is correct GIVEN M1, M2 (Tier L, cited, not machine-checked).

### Inequalities of the box test
- Hessian of log-sum-exp = c1^2 A^T Cov_w A + sum_l U_l H_l: correct.  Covariance lemma with lower weights wl <= w(p)
  (v^T Cov_w v = min_c sum w (v.x - c)^2 >= min_c sum wl (...)^2): correct; F2 clamp correct.
- q_box mean-value enclosure, Taylor with Lagrange remainder, quad_lower (separable min of -g_j|t_j| + mu t_j^2/2, and
  -sum g + 5 mu/2 when mu <= 0), Loewner perturbation rho = max row sum of radii (valid for symmetric perturbations),
  lam_lower (float bisection proposes, Arb LDL pivots certify; Arb Gershgorin fallback): all correct.
- Float paths: select() (float centre, only chooses a subset -> any subset is a valid lower bound), split scores, float
  bisection in lam_lower (certified afterwards), mu_f used together with the Arb test mu > 0: none affects soundness.
- Volume bookkeeping: depth-d leaf has volume 2^-d of the root (one bisection per level); recomputed from the checkpoint:
  open volume from the 45264 frontier boxes = 3.3724e-4, equals 1 - covered. OK.

### Defects found so far
- D1 (overclaim, RESULT/headline): "Phi > Phi* on 99.966 % of the reduced root box (closed + infeasible leaves)".
  Recomputed from runs/main_ckpt.json: CLOSED-by-value volume = 0.01575 of the root box; INFEASIBLE (outside the Minkowski
  domain, no lattice there) = 0.98391; open = 3.372e-4.  The feasible part of the root box is at most 0.01609, so the
  certifier has proved Phi > Phi* on about 97.9 % of the (upper bound on the) feasible volume, and about 2.1 % of the
  feasible volume is still open.  "99.966 %" mixes excluded volume with certified volume; it is not a statement about Phi.
- D2 (rigour slip, local test, numerically harmless): tail_bounds() bounds Ht = sum_tail exp(c1 q) * 3|z|^2 by
  2*78 (R+1)^4 e^{-c(R+1)^2}, i.e. it uses #{|z|_inf=n} * |z|^2 <= 26 n^2 * 3 n^2 = 78 n^4.  With the extra factor 3 of
  |m.h| <= 3|z|^2 max|h| the correct constant is 26 * 9 = 234 (factor 3 missing).  Tail is ~1e-185 against S ~ 1e-25 and
  min mu >= 6.5, so the conclusion of the local test is unaffected, but the code as written is not a valid bound.
- D3 (control design gap): the PF(a) audit flags a fault purely from (coverage_exact AND delta > 0 AND an mcc rep in the
  root box); it is the NC acceptance rule applied to a faulty run, so it cannot detect an unsound comparator in the main
  run (delta = 0).  PF(a) does show the box test closes near mcc once the target is 0.02 below Phi*.

## 2. Independent computations (scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/verify_f10s1/)
- Phi* by brute force in Arb (python-flint arb_mat, mcc basis, |z_i| <= 6, no producer code): log(theta-1 + theta*-1)
  = -57.90320095187578507356154411979..., log 2(theta-1) and log 2(theta*-1) agree to 1e-56 (isoduality confirmed).
  Matches the producer's Phi* = -57.9032009518757850735615441 (+-2e-27).  det G_mcc = 1.
- Independent float64 evaluator (numpy, |z_i| <= 7, both G and G^-1): Phi at the 3 reps = Phi* to 1e-14.
- Reduced re-run of the unmodified process() (rerun.py): (A) fresh root B&B levels 0-17 reproduces the producer's counts
  exactly (closed 38/94/252 at levels 15/16/17, cumulative infeasible 1291 at level 13); (B) 600 random boxes of the depth-27
  frontier processed 4 more levels: 780 more closed, 1534 still open (the frontier keeps growing, consistent with K3).
- Closed boxes (1164 from A+B): float Phi at 32 corners + 20 random points + centre: min Phi - Phi* = 0.181 > 0;
  3^5-grid samples: producer LB <= sampled Phi in every box (min gap 0.138, 0 violations); bounded Powell minimisation in
  the 40 tightest closed boxes: min Phi - Phi* = 0.170 > 0.  No unsound closure found.
- Infeasible boxes (8705): 261150 uniform samples, 0 satisfy all the Minkowski / ordering / abc conditions.  No wrong
  exclusion found.
- Float multistart (Nelder-Mead + Powell over Cholesky parameters of det-1 Gram matrices): 24 starts completed (the run
  then hit a singular-matrix error in my script), all 24 converge to Phi* (|diff| <= 3e-14).  No K1 candidate.
- Local part: the k=16 log (runs/local_k16.log) is consistent; D2 above does not change it.  Local boxes were never used by
  the main run (stats local = 0), so the local part has no effect on the reported metric.

## 3. Verdict
The NOT PROVED / not refuted outcome (K3) holds up.  I found no unsound step in the box test, the domain, the comparator or
the bookkeeping, and the reduced re-run reproduces the producer's counts.  Corrections required:
D1: drop or reword "Phi > Phi* on 99.966 % of the root box".  Phi > Phi* is certified on 1.575 % of the root box (about
97.9 % of the feasible volume); 98.39 % of the box is excluded as infeasible.  D2: fix the tail constant (234, not 78).
D3: PF(a) only tests the NC rule, not the comparator of the main run.
