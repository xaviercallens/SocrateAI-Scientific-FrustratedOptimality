# F13 / T2 independent verification (adversarial verifier, 2026-12-15)

Verifier != producer. Scratch code: /home/xavkal/.claude/jobs/f03577c1/tmp/f13_T2/ (outside the repo). Producer files
not modified. Written incrementally; final verdict at the end.

## V0. Reading (PREREG T2, LOG.md, RESULT.md, all T2 code, Bavard arXiv:1411.2142 pp. 3, 46-48 in lit/)
- Bavard text checked: p. 3 says gamma_5^isod = mu_{3,2} (Cor. 4.29), mu_{3,2} not determined; p. 47 gives
  mu_{4,1} = 7/5 via [Bav07] and Lambda_5, hat-Lambda_5 (in V_{3,2}), Lambda^c_5 equivalent; so gamma_5^isod >= 7/5.
  Producer's citation is accurate. (Note: T1-specific audit items of the task - a-direction enclosures, Arb boxes -
  do not apply to T2, which has no branch-and-bound certificate.)

## V1. Independent exact arithmetic (own code v_exact.py: exact LDL^T + Fincke-Pohst in Fractions, not the producer's
Cauchy-Schwarz box enumeration) - CONFIRMED
- Lambda_5 (eq. 53): det 1, det* 1; shells of L AND of L*: (7/5, 20), (8/5, 10), (2, 20), (13/5, 10) up to norm 3.
  hat-Lambda_5 and Lambda^c_5 give identical shells (consistent with Bavard's "equivalent").
- Producer's isoduality U: U L5^{-1} U^T = L5 holds exactly; det U = -1 (unimodular). |Aut(Lambda_5)| = 240 (own
  backtracking, different vector order). D4: det 4, min 2 (24), dual min 1 (24), |Aut| = 1152. D5: min 2 (40),
  dual min 1 (10). (7/5)^5 = 16807/3125 > 4 and < 8. So S2's numbers and the D4 facts in S1 are reproduced exactly.
- Producer's exact.py reviewed: the box bound z_i^2 <= (z^T Q z)(Q^{-1})_ii is a correct Cauchy-Schwarz bound;
  isometries() does not check det U = +-1, but this is implied (det A = det B in every use). it08 identifies the
  ROUNDED matrix 5Q exactly; the float end-point is within 1e-6 (actually ~4e-15) of it - fair to call [B] for the
  rounded lattice, [X] for "the end-point is that lattice".

## V2. NEW exact result: Lambda_5 is a strict local maximum of mm (own code v_localmax.py, v_localmax2.py) [B]
Gradients on Sym(5): g_v = v v^T for the 10 pairs of minimal vectors of L, h_w = -(Pw)(Pw)^T for the 10 pairs of
L* (P = Q^{-1}); tangent space of det = 1 is <P, D> = 0. Exact identity: sum_v v v^T = sum_w (Pw)(Pw)^T (all 20
weights equal, c = 0; neither sum is proportional to P separately), and rank span{g_v, h_w, P} = 15 = dim Sym(5).
Hence along every nonzero tangent direction some active constraint decreases at first order, so Lambda_5 is a STRICT
local maximum of min(N, N*) (Voronoi-type argument; the hand step is standard). Same certificate for D4 (weights
1/6, 1/3; rank 10). This upgrades "Lambda_5 is a local max" from [X] (search) to [B]+[C]; global maximality stays [X].

## V3. Physics link re-checked with own code (v_hess.py: jax autodiff, full basis chart) - CONFIRMED [X]
- F_a values reproduced to 13 digits: D4 1.3834075235437 / 1.3988105429584 (a = 40 / 80); Lambda_5 1.3706448300203
  / 1.3853224150102; D5 1.3011845208003 / 1.3103462157869.
- Autodiff gradient at D4, Lambda_5, D5 is 3e-14..2e-13 (exact critical points, not the 1.5e-4..6e-4 FD residue of
  it07). Hessian: exactly the expected number of trivial zero modes (7 for d = 4, 11 for d = 5); nontrivial part
  negative definite at D4 (9/9) and Lambda_5 (14/14; softest -2.95 at a = 40, -6.58 at a = 80), D5 has 10/14
  positive directions at both a (it07 reported 9/14 at a = 80 - FD threshold artefact, conclusion unchanged).
- Rule O3 gap in it11: the "best minimiser" it11 identifies is, in all four runs, start 0 = the SEED (the exact M_d
  Gram), so it11 as written compares M_d with itself. Re-done on the best RANDOM start (v_physrandom.py, own shell
  code): d4 a40 start 28, d4 a80 start 6, d5 a40 start 9, d5 a80 start 12 - all have shells of L and L* equal to
  D4 (24,24,96,24,144,96) resp. Lambda_5 (20,10,20,10,50,60), F within 3e-14 of the seed. So the conclusion holds;
  the it11 output should say so (presentational defect, not a wrong result).

## V4. Literature: a certified upper bound the producer missed [L, secondary]
Oggier, Liu, Liu, arXiv:2501.08105 (2025), Table 1 (citing Sawatani-Watanabe-Okuda 2010 and Martinet 2003), lists
the Berge-Martinet constant gamma'_5 = gamma'_{5,1} = sqrt2, attained by D5 (also gamma'_4 = sqrt2 by D4). Since
mm(L) = min(N, N*) <= sqrt(N N*) <= gamma'_5, this gives max mm <= sqrt2 = 1.41421 in d = 5, i.e.
7/5 <= max mm <= sqrt2 (gap 0.0142). RESULT.md "Not shown" says only the Hermite bound 8^{1/5} = 1.5157 is
available - this should be corrected (citation read through a secondary source only; primary not read by me).
In d = 4 the same bound gives a second proof of S1's inequality (uniqueness still needs the equality case).
No post-2014 paper determining gamma_5^isod (= mu_{3,2}) was found in one alphaXiv search (not exhaustive).

## V5. Re-runs of producer controls (outputs in scratch, producer files untouched) - CONFIRMED
it02_exact.py, it10_controls.py, it08_cluster_exact.py re-run: outputs byte-identical to it02/it10/it08_output.txt.
(it03/it04/it09 search.py not re-run because it writes into runs/ by resume; replaced by V6.)

## V6. Independent search for counterexamples (own code v_search.py: smooth log-sum-exp surrogate, jax autodiff,
L-BFGS, beta annealed 20 -> 2e4, own LLL, Gaussian and anisotropic starts, seeds disjoint from producer) [X]
- d = 5, max-min mode: 239 starts completed (crashed at start 239 on a non-PD Cholesky; 1 NaN end-point); raw
  classes 1.4 (x130, kissing 20/20), 1.3893555 (x17), 1.3831619 (x91, kissing 20/30). All 108 sub-7/5 end-points
  polished by the producer's LP ascent (used only as a polisher): 78 -> 7/5 (Lambda_5 shells), 30 -> 1.389362065439.
  Max over everything: 7/5. NO value above 7/5. The 1.38316 class is an artefact of the surrogate (near the
  Coxeter pair A5^2/A5^3, whose mm I computed exactly-in-float as 1.383162: N(A5^2) = 1.383162, N(A5^3) = 1.445962;
  A5^2, A5^3 are not in the producer's candidate list but are below 7/5).
- d = 4, max-min mode: 150 starts, 148 at sqrt2 (D4, 24/24), 2 NaN. d = 3 control: 29/29 end-points polish to
  mcc (1+sqrt2)/2 (raw surrogate end-points mostly at 1.19055 - surrogate bias, removed by polishing).
- Physics mode (beta = pi a, i.e. exactly -(1/(pi a)) log V_a): d = 5 a = 80, 80 random starts: best F =
  1.3853224150102 = F_a(Lambda_5) (x55), others 1.3759824 (x10), 1.3535715 (x15); d = 5 a = 40, 50 starts: best
  1.3706448300203 = F_a(Lambda_5) (x39); d = 4 a = 80, 40 starts: best 1.3988105429584 = F_a(D4) (x39). Values and
  competitor classes agree with the producer's it05/it06 to the printed digits. No lower energy found.

## Verdict: ACCEPT WITH NOTES
Verified as stated: S1 (d = 4: M_4 = D4, given Korkine-Zolotarev [L]); S2 (d = 5: max mm >= 7/5 > 4^{1/5}, so the
maximiser is neither D5 nor D5*), all exact numbers re-derived with independent exact code; metric (gap -1e-15 = 0)
reproduced in spirit by an independent search (no value above 7/5 in 239 + 108-polished starts); physics link [X]
confirmed by independent multistart and autodiff Hessians; kills not triggered. Additions: Lambda_5 is a STRICT
local max of mm [B]+[C] (V2); max mm <= sqrt2 [L, secondary] (V4). Notes: correct the "only Hermite bound"
statement; it11 identifies the seed, not a random-start minimiser (conclusion still holds, V3); M_5 = Lambda_5
globally remains [X]; seeds_d4/d5.npy generation not scripted.
