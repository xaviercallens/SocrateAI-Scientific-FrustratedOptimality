# H2 autoresearch log (2026-12-14)

Hypothesis H2 of ../HYPOTHESES.md, rules of ../PREREG.md. One metric: certified lower bound of
D(a)/(theta_FCC(a) - 1), D(a) = theta_FCC(a) + theta_BCC(a) - 2 theta_mcc(a), at the best a.
Remark fixed at it2: the metric is increasing and unbounded in a (theta_BCC - 1 decays more slowly than
theta_FCC - 1), so "best a in [1, 30]" is the endpoint a = 30; the bounded quantity D/(T_a(FCC) - 2) is reported
next to it. The threshold and the kill criterion were not changed.
Cores 2,3 only (taskset). CPU used: about 30 min in total (cores shared with other jobs, wall time longer),
of which about 9 min in the two discarded runs.

| id | single change | metric before | metric after | keep/discard | note |
|---|---|---|---|---|---|
| 1 | exact Gram matrices of BCT(A,C); covolume, shells, isoduality of mcc, Bain duality (it01_exact.py) | none | none (structural) | KEEP | U in GL3(Z) with U^T G(A,C)^{-1} U = G(2/A,4/C) exactly; mcc: det 1, 8 minimal vectors of norm (1+sqrt2)/2; "c/a = 2^(1/4) from memory" confirmed by exact computation |
| 2 | scan of D(a) on [1,30], step 0.05, float and Arb at each grid point (it02_scan.py) | none | 268.09 at a = 30 (Arb at a grid point); 0.011 at a = 10.80 | KEEP | KILL NOT TRIGGERED: D > 0 at 386 of 581 grid points, one sign change, first positive grid point 10.75; float and Arb signs agree everywhere |
| 3 | Arb certificates of sign at fixed points with enclosed tails + positive/negative controls (it03 C1, PC, NC) | 268.09 (grid) | 268.0928484270093455 at a = 30; 0.3469898552 at a_1 = 12; 3.828389 at a = 16 | KEEP | D(1.327), D(3), D(6) < 0 and D(12), D(16), D(30) > 0: the sign flips as required. Controls: Poisson identities hold to 1e-88; wrong lattice c/a = 1.25 fails isoduality; "D(1.327) > 0" not certifiable |
| 4 | bracket of a_c + sign on whole intervals + tail a >= 30 (it03 C2-C4) | same | same | KEEP | a_c in [10.74452094275914230141521001577962643713392, ...3400], width 7.3e-41; D < 0 on [1, a_c - 1e-6] (5837 pieces), D > 0 on [a_c + 1e-6, 30] (3515 pieces), D' > 0 on the gap, D > 0 on [30, inf) analytically: unique zero on [1, inf) |
| 5 | Arb gradient and Hessian of T_a at mcc, FCC, BCC at fixed a (hess.py, it05) | same | same | KEEP | gradient = 0 to 1e-86 at the three lattices (control: non-zero at c/a = 1.1); Hessian at mcc not PD at a = 1.327, 3, 6, 9 (Bain eigenvalue < 0: negative control behaves), PD at a = 10, 10.7, 10.8, 12, 16, 24, 30; Hessian matches finite differences of the certified theta |
| 6 | PD on a whole a-interval by Gershgorin on the interval Hessian matrix | same | no result | DISCARD | stopped after 231 CPU s: off-diagonal entries that cancel exactly get a large radius under interval evaluation |
| 7 | same goal, using the exact diagonality of the Hessian (Lemma H, symmetry) and the 5 diagonal entries only | same | same | KEEP | all 5 entries > 0 for every a in [a_h + 1e-6, 30] (14411 + 5068 pieces); a_h in [9.861032025804360777551, ...561] |
| 8 | Bain-path profile of T_a at 5 values of a (it06_bain.py) | same | same | KEEP | three wells at a_c (BCC, mcc, FCC) separated by barriers of 0.75 % of T - 2: first-order picture; at a = 20 BCC and FCC are local maxima along the path |
| 9 | multi-start minimisation, float64 final evaluation, no guard (it07 v1) | same | no result | DISCARD | crashed at a = 6 (singular matrix in a line search); its a = 2 value was 3e-12 (relative) below FCC, a float64 artefact (gone with the long double evaluation of v2) |
| 10 | it07 v2: guarded objective, final values in long double, 24 starts at 9 values of a | same | same | KEEP | (c) NOT falsified: a = 10.8, 12, 16, 24, 30: best = mcc to 1e-15..3e-15 relative (threshold 1e-9); a = 2, 6, 10, 10.7: best = FCC/BCC; other local minima exist (listed in RESULT.md) and are higher |
| 11 | control: single Gaussian (one weight set to 0), 10 starts at a = 0.5, 2, 6, 12 | same | same | KEEP | returns BCC at a = 0.5 and FCC at a = 2, 6, 12 (relative difference to FCC <= 1.3e-15), as in the Luo-Wei theorem: the search code can return FCC |
| 12 | scale a_s where FCC/BCC stop being local minima of T_a (it10_spinodal.py) | same | same | KEEP | a_s in [13.74789730491248863738965, ...39642]; signs of the diagonal entries certified at both ends |

Final metric: 268.0928484270093455152605 +/- 4.6e-23 at a = 30 (unbounded in a; 0.3469898552038374 at a_1 = 12).
Kill criterion: not triggered. Falsification criterion of (c): not triggered at the 9 tested values.
