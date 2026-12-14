# H4 result: universal optimality on Narain moduli space (c = 2, 3), F9 frontier, 2026-12-14

Status: NOT KILLED. Conjecture (b) survives every preregistered test at Tier X. The LOCAL version is proved
(certified in Arb plus short proofs) for every beta > 0. The global statement stays a conjecture with numerical evidence.
Session note: the test session crashed after it10. LOG.md was rebuilt from the outputs, and it11 and it12 were run in a
recovery session (see LOG.md). Nothing here has had the adversarial verification of PREREG step 4 yet.

Tiers: [C] proved here (proof below), [L] cited, [B] certified with Arb, [X] floating point.

## Statement

Notation: theta_M(beta) = sum_{v in Z^{2c}} exp(-pi beta v^T M v), M = M(G,B) the Narain Gram matrix (HYPOTHESES.md H4).
Lambda(R) is the Narain point of a simply-laced root lattice R of rank c (G = C/2, B_ij = C_ij/2 for i < j), the
"enhanced symmetry point" with lattice {(x, y) in R* x R* : x - y in R}.

1. [C] Every Narain lattice is isodual (M^-1 = J M J, J = [[0, I], [I, 0]], J in GL(2c, Z)), so theta_M(1/beta) =
   beta^c theta_M(beta) for every M. Any comparison between Narain points at 1/beta is the same comparison at beta.
   Only beta >= 1 matters. (H4(a); checked in floating point to 6e-15 in it01.)
2. [C] At Lambda(R), for every irreducible simply-laced R and every beta > 0, the gradient of theta on moduli space
   vanishes and the Hessian is lambda_R(beta) * Id on the c^2-dimensional tangent space, with
   lambda_R(beta) = (16 beta / c^2) sum_{k in R*/R} f_k'(beta) (beta f_k'(beta) + (c/2) f_k(beta)),
   f_k(beta) = sum_{x in R + k} exp(-pi beta |x|^2). (Also [X]: the boost Hessian has spread 1e-15 and matches the formula to 5e-15, it03.)
3. [B + C] **Lambda(A_2) (c = 2, the SU(3)_1 point) and Lambda(A_3) (c = 3, SU(4)_1) are strict local minima of
   theta_M(beta) on Narain moduli space for EVERY beta > 0.** This holds by an Arb-certified analytic criterion for
   all beta >= 1 (margins 36.49 and 39.84, enclosed to 1e-14; it08), cross-checked by 500-ball subdivision of [1, 6] and
   by 7 point enclosures (lambda_A2(1) = 2.28847232763226558401793046367 +/- 6e-31). Statement 1 extends it to beta < 1.
4. [X] Conjecture (b), global: Lambda(A_2) minimises theta_M(beta) over the whole c = 2 Narain moduli space at every
   tested beta, and Lambda(A_3) does the same at c = 3 for beta = 2 and 4. **Preregistered metric, final value:
   8.99e-15** (it05, well-conditioned chart; prediction "0 within 1e-10": met). Evidence: 200 starts x 7 betas in
   the (G,B) chart (it04), 60 starts x 7 betas plus a 100 576-point grid over F x F in the T,U chart (it05), and 16 + 8
   starts at c = 3 in two charts (it09, it10). No converged start ends anywhere other than the reference point.
5. [X, exploratory, outside the preregistered metric] Local minimality at all beta is NOT generic among enhanced points.
   On beta in [1, 4], lambda_R > 0 throughout for A1..A5, D4 (= E8, consistent with CKMRV) and D5. lambda_R changes sign
   (a local MAXIMUM near beta = 1, a local minimum for large beta) for A6..A8 and D6..D8. lambda_R < 0 on all of [1, 4]
   for E6, E7 and E8. E8 at beta = 1 and 2 is also [B] (it07 negative control). So at c >= 6 the natural enhanced points
   are not universal minimisers on moduli space. This is a float screen (it11), with no sign certified except A1, A2, A3,
   D4 and E8.

Consequence for the index: if (4) is true, Phi^N_2 = Phi^N_3 = 0 (Narain-restricted index). Statement (3) proves only
that no SMALL deformation of Lambda(A_2) or Lambda(A_3) lowers theta at any scale.

## Proofs

**Prop. 1 (isoduality).** M(G,B) = E^T E with E = [[e^-T, 0], [0, e]] [[I, -B], [0, I]] and G = e^T e. A direct
block computation gives M^-1 = J M J. So the dual lattice (Gram M^-1) is integrally equivalent to the lattice itself,
and Poisson summation gives theta_M(1/beta) = beta^c theta_{M^-1}(beta) = beta^c theta_M(beta) (det M = 1, rank 2c).
Hence f_{1/beta} = beta^c f_beta as functions on moduli space, and minima, local minima and Hessian signs transfer.

**Prop. 2 (gradient and Schur).** Tangent vectors at a point are boosts exp(eps X), X = [[0, T], [T^T, 0]], T in R^{c x c}.
The stabiliser of Lambda(R) in O(c) x O(c) contains W(R) x W(R), acting by (x, y) -> (w1 x, w2 y): a Weyl group acts
trivially on R*/R, so x - y in R is preserved. It acts on T by T -> w1 T w2^T, i.e. on V (x) V, where V is the reflection
representation of W(R). For irreducible R, V is absolutely irreducible (real) and has no invariant vector, so V (x) V is
an absolutely irreducible representation of W x W without invariant vectors. theta is invariant, so the gradient is an
invariant vector, hence 0. The Hessian is an invariant symmetric form, hence a multiple of the identity (Schur).
Its value is lambda = trace / c^2. The second boost derivative (it03 docstring) is
sum e^{-pi b q} [(pi b)^2 (4 pL^T T pR)^2 - 4 pi b (|T^T pL|^2 + |T pR|^2)]. Summing over the orthonormal basis E_ij
(sum (pL^T E_ij pR)^2 = |pL|^2 |pR|^2, sum |E_ij^T pL|^2 = c |pL|^2) gives the trace
sum e^{-pi b q} [16 (pi b)^2 |pL|^2 |pR|^2 - 4 pi b c (|pL|^2 + |pR|^2)]. The lattice is the disjoint union over k of
(R + k) x (R + k), with q = (|x|^2 + |y|^2)/2 in the normalisation where the f_k above are its factors. So the sum
factorises into products of f_k and f_k' (pi sum |x|^2 e^{..} = -f_k'), which gives the stated formula. [C. The
normalisation is not re-derived by hand here. It is fixed by the agreement to 5e-15 with the boost Hessian computed
from the lattice (it03), and by the c = 1 Arb positive control against an independent theta3 formula (it07).]

**Prop. 3 (lambda > 0 for all beta >= 1: sufficient criterion, implemented in arb_hessian.allbeta_certificate).**
Write T_k = f_k'(beta f_k' + (c/2) f_k), so lambda = (16 beta/c^2) sum T_k.
(i) Trivial coset (roots, q0 = 2, n0 roots): T_0 >= (c/2) f_0' f_0 >= -D e^{-pi beta q0}, with
D = (c/2) pi q0 n0 (1 + eps0) f_0(1). This holds because |f_0'(beta)| e^{pi beta q0} is non-increasing and f_0 is decreasing.
(ii) A non-trivial coset with minimal norm q1 and n1 minimal vectors: f_k <= n1 e^{-pi beta q1}(1 + eps), where eps is
taken at beta = 1 (non-increasing), and |f_k'| >= pi q1 n1 e^{-pi beta q1}, so
beta|f_k'| - (c/2) f_k >= n1 e^{-pi beta q1} (pi beta q1 - (c/2)(1 + eps)). The bracket increases in beta and is
certified > 0 at beta = 1 for every non-trivial coset, so T_k >= pi q1 n1^2 br_k e^{-2 pi beta q1} >= 0.
(iii) Keep the cosets with q1 = qmin. Then sum T_k >= lhs e^{-2 pi beta qmin} - D e^{-pi beta q0}. When
2 qmin <= q0 the ratio of the two terms is monotone in beta, so lhs > D e^{-pi (q0 - 2 qmin)} at beta = 1 suffices.
A_2: qmin = 2/3; A_3: qmin = 3/4. Both certified (it08). The tails of every coset sum are enclosed with q >= mu |x|^2,
C - mu I positive definite checked in exact rationals.

## What is certified vs float

- Certified (Arb, 200 bit, enclosed tails): lambda_A2, lambda_A3 > 0 at 7 betas, and the all-beta >= 1 criterion with
  subdivision (it07/it08). Positive controls (c = 1 SU(2) against an independent formula; D4 -> E8) and the negative control
  (E8 x E8: lambda < 0, certificate refuses) behave as required.
- Proved by hand here, not machine-checked and not yet adversarially reviewed: Props 1-3 above.
- Float only (Tier X): all global statements (it04, it05, it09, it10), the it11 ADE screen, the it12 control, and the
  identification of lambda_point(C) with the glue lattice {(x, y): x - y in R} (shells and theta agree with the coset sums).
- Not covered at all: the it05 grid stops at T2, U2 <= 3. The docstring of it05 cites a "Lemma 2 of RESULT.md" for the
  cusp, but that lemma was never written. The cusp region (theta - 1 grows as a short vector appears) is therefore argued
  only heuristically. The c = 3 search is thin: 2 of the 3 planned betas, 24 starts in total, no grid.

## Kill criteria status (fixed in HYPOTHESES.md, not loosened)

- c = 2, "a point below Lambda(A_2) by > 1e-9 relative, reproduced from two starts": NOT triggered. The only candidate
  (it04, beta = 1, 1.89e-9, a single start with nit = 0 in an ill-conditioned chart) was refuted at 60 digits: it lies
  5.5e-9 ABOVE the reference (it06).
- c = 2, "negative Hessian eigenvalue at a tested beta": NOT triggered. It is impossible at any beta > 0 by (3) [B + C].
- c = 3 (same protocol): NOT triggered at the tested betas, but the protocol was run only partially (see above).
- Budget: 12 of 12 iterations. CPU about 65 min against about 45 min preregistered: an overrun, disclosed in LOG.md.

## Literature checked vs not

Checked (read or abstract): Chu-Jung arXiv:2610.22633 (read in the sweep: Delta_1 <= 2/3 at c = 2 with equality only at
Lambda(A_2), the beta -> infinity corner; E8 is Narain, Leech is not); arXiv:2612.03720 "Extremal Geometry of Narain
Lattices" (abstract: scalar gap only); a recovery alphaXiv search on 2026-12-14 ("Narain partition function minimised at
enhanced symmetry points, all temperatures"). Its titles and abstracts: Luo-Wei 2605.07580, Maloney-Witten 2006.04855,
Afkhami-Jeddi et al. 2006.04839, Benjamin et al. 2107.10744 (harmonic analysis), 2611.02515, 2412.13932, 2510.19674.
None states an all-beta minimality of theta on Narain moduli space.
NOT read, and these are the main novelty threats: Ginsparg-Vafa 1987 and the string literature on extrema of one-loop
vacuum energies at enhanced-symmetry points (critical points by symmetry are folklore there; Prop. 2's gradient part
is surely known); arXiv:2307.13745 (O(16) x O(16) heterotic on a circle: one-loop potential extrema); the classical
c = 1 source for "the square/self-dual radius minimises theta3(b/r^2) theta3(b r^2)" (Montgomery 1988 for planar
lattices, from memory). The c = 1 statement Phi^N_1 = 0 in the radius family is reproduced in it12 [X] but not cited exactly.
Before any claim: search for "local minimum of the partition function at SU(3) point", "Hessian Narain moduli enhanced
symmetry", and the Laplacian-eigenvalue literature on O(c,c)/O(c)xO(c).

## Reproduction (from this directory)

    PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python; ARB=/mnt/data/xdev-cache/venv-arb/bin/python
    R="taskset -c 2,3 nice -n 10"
    $R $PY it01_build.py; $R $PY it02_gradient.py; $R $PY it03_hessian.py
    $R $PY multistart.py 2 200 4 0.5 it04_multistart_c2_a.json 1 1.5 3 6     # ~20 min
    $R $PY multistart.py 2 200 4 0.5 it04_multistart_c2_b.json 1.25 2 4      # ~13 min
    $R $ARB -I hp_eval.py it04_multistart_c2_a.json
    $R $ARB -I arb_hessian.py                                                 # it07 + it08 -> it07_arb_hessian.json
    $R $PY it05_tensor.py                                                     # ~25 min
    $R $PY multistart_c3.py GB 16 9 it09_multistart_c3_GB.json 2 4
    $R $PY multistart_c3.py wedge 8 10 it10_multistart_c3_wedge.json 2
    $R $PY -I it11_ade_screen.py; $R $PY it12_control.py

(The argument lists of it01-it03, it04 and hp_eval are read from the scripts' usage lines and the output files. The
first session left no command log.)

## Next steps (not run: budget exhausted)

Adversarial check of Props 2-3. Write the cusp lemma for the T,U chart. Run c = 3 at beta = 1 with more starts and a
grid in the wedge chart. Certify the sign changes of it11 (A6: beta ~ 1.117) in Arb. Read the not-read items above.
