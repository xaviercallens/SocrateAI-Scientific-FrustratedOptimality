# Physics literature review for the m.c.c. lattice phase (P1-P3) - written incrementally

Started 2026-12-15. Scope: prior art in physics for the F9-H2 result (m.c.c. = BCT c/a = 2^{1/4} beats FCC/BCC for the
self-dual two-Gaussian potential f_a, a > a_c = 10.7445...) and, above all, mathematical METHODS that could prove P1-P3.
Reading codes: READ (sec) = text returned by a tool and read at the section given; ABS = abstract/listing only;
MEM = from memory, NOT verified (flagged, never used as evidence).
Raw search logs: raw/PHYS_*.log (+ raw/json/), produced with tools/search.py (zbMATH Open API, arXiv export API,
generic User-Agent, only scientific terms and published authors' names sent) and raw/PHYS_alphaxiv.log (alphaXiv MCP).

(status: complete 2026-12-15; Q4 added 2026-12-17, same reading codes and raw/ convention, searches tagged `Q4_*`)

## 0. Headline findings so far (updated as the review proceeds)

H-1. The name and the lattice are classical. "m.c.c." = Conway-Sloane's "mean centred-cuboidal" lattice, the unique densest
     ISODUAL lattice in R^3 (J. H. Conway, N. J. A. Sloane, "On lattices equivalent to their duals", J. Number Theory 48 (1994)
     373-382, Thm 2 as cited by Cooper-Schwerdtfeger; NOT read by me). It sits at A = 1/sqrt2 on the one-parameter Bain/cuboidal
     path A=1 FCC, A=1/sqrt2 mcc, A=1/2 BCC, A=1/3 acc (Robles-Navarro, Cooper, Buchheit, Busse, Burrows, Smits, Schwerdtfeger,
     arXiv:2504.07338, READ p.7, 9-10, 43; Cooper-Schwerdtfeger arXiv:2501.05746, READ in full). 2504.07338 p.7: mcc "has not been
     observed in nature so far". In these papers mcc is a waypoint, never a minimiser (LJ, LJ+ATM, Epstein).
H-2. A proved non-cubic (body-centred tetragonal) lattice ground state for a physical potential in 3D EXISTS:
     Luo-Wei, arXiv:2611.19696 (LJ, Thm 1.1, READ p.1-3): FCC -> BCT L_X -> simple hexagonal as covolume grows, with
     X(V) in (0.23, 0.307) (beyond BCC, towards acc; NOT the mcc point X = 1/sqrt2 = 0.707). LJ is not completely monotone.
     For COMPLETELY MONOTONE potentials no non-FCC/BCC lattice ground state was found in anything read (Yukawa: BCC/FCC only,
     Luo-Wei arXiv:2610.31456 Thm 1.1; Coulomb: BCC, Muratov-Novaga arXiv:2610.29732 Thm 1; Gaussian, Epstein: FCC/BCC,
     Luo-Wei arXiv:2609.17356). Verdict for "m.c.c./BCT phase in a self-dual two-scale Gaussian potential": NOT FOUND.
H-3. Our result appears to contradict a published physics conjecture. Torquato-Stillinger, "New duality relations for
     classical ground states", PRL 100 (2008) 020602, arXiv:0710.5315 (READ, p.8-9, "Conjecture"): every admissible potential
     completely monotone in distance OR SQUARED distance has, in 2<=d<=8 and d=24, the densest-packing Bravais lattice as
     ground state for rho<=rho1, its reciprocal for rho>=rho2, and coexistence in between; in d=3 this means FCC / BCC /
     FCC+BCC coexistence. f_a is admissible and CM in r^2. Tier X check (physics_checks/ts_conjecture_check.py, mpmath 90 digits,
     output ts_conjecture_check.out): at density 1, E_FCC = E_BCC exceeds E_mcc by 9.804e-21 (a=12) and 1.439e-26 (a=16), and
     no chord of min(E_FCC,E_BCC)(v) over the grid (v in [0.4,2], spacings down to 2^-48 around v=1) goes below E_FCC(1).
     Analytic sketch: E_L(v) = 1/v - a^{-3/2} + O(e^{-c a}) terms (Poisson on the second Gaussian), so 1/v (curvature 2)
     dominates; the Maxwell gain at v=1 is at most ~ (dE_FCC/dv - dE_BCC/dv)^2/16 ~ 1e-50 at a=16, far below 1.4e-26.
     Hence for a > a_c the ground state at density 1 is none of FCC, BCC, FCC+BCC coexistence: the TS conjecture fails in d=3
     for this CM potential (Tier X numerics + sketch; needs an Arb proof, cheap). The d=5,7 failures (Cohn-Kumar, PRE 78
     (2008) 061113, arXiv:0811.1236, ABS only; cited as such in Cohn-Kumar-Schurmann arXiv:0911.2169 p.3, READ) are known;
     a d=3 counterexample was NOT FOUND in what I searched (raw/PHYS_alphaxiv.log, "Torquato-Stillinger" queries).
     Caveat: TS also speak of "admissible" = bounded, integrable; f_a is both. This is the single most quotable prior-art
     consequence of H2; wording must stay "contradicts the conjecture as stated", Tier X until certified.
H-4. Our energy T_a(L) = theta_L(a) + theta_{L*}(a) is EXACTLY a Torquato-Stillinger "self-dual potential" energy
     (v + v~ with v~ the 3D Fourier transform of v), and it has exactly the "primal + dual positive convex kernels" form that
     the 2026 computer-assisted proofs exploit (Ewald functional P(L,c) of Luo-Wei Yukawa; H_1(Y) of Muratov-Novaga). Their
     reduction and certification machinery transfers essentially verbatim (Section 3, ideas I1-I3).

## Q1. Quantum fluids, vortex lattices, Coulomb/Yukawa crystals

### (a) Known results
- Mueller-Ho, "Two-component Bose-Einstein condensates with a large number of vortices", PRL 88 (2002) 180403, cond-mat/0201051 [ABS]:
  numerical phase diagram triangular -> square -> rectangular -> ... as the inter-component coupling grows.
- Kasamatsu-Tsubota-Ueda cond-mat/0303125; Aftalion-Mason-Wei arXiv:1111.6714; Aftalion-Blanc-Nier cond-mat/0508521 [ABS/listing].
- Luo-Wei-Zou, arXiv:2110.08728 [READ pp.1-9, 13, 22-24, 27, 31]: two-component lattice energies
  E = sum over the two sublattices of a completely monotone F; the square lattice is optimal for the coupling in [1/3, 2/3]
  for EVERY CM F. Tools: the involution z -> (z-1)/(z+1) swaps the two sublattice theta sums and fixes the square lattice;
  the Montgomery-type operator L Y = y^-2 (y^2 Y')' >= 0; AM-GM balancing X e^{-pi a y} + Y e^{-pi a/y} >= 2 sqrt(XY) e^{-pi a (y+1/y)/2}.
- Luo-Wei, arXiv:2610.12203 [READ]: full proof of the Mueller-Ho phase diagram. Ingredients: the phase boundaries are the points
  where the Hessian at the symmetric (self-dual) point changes sign (direct analogue of our a_h); concavity in the coupling of
  min over shapes (an infimum of affine functions) gives a unique crossing; then 1D reductions on the fundamental domain.
- Luo-Wei, ARMA 243 (2022), arXiv:2004.13882 [ABS]: earlier two-component results.
- Luo-Wei, arXiv:2610.31456 [READ Thm 1.1, Sec 2-4 in part]: 3D Yukawa, BCC for kappa < kappa* ~ 1.7179, FCC above, at unit covolume.
  Method: Ewald split into a positive primal + dual functional P(Y); separate matrix convexity of Y and Y^{-1} in each Iwasawa
  coordinate gives a tangent bound P(Y) >= p + tr{S(Q-Y) + T(Q^{-1}-Y^{-1})} that is maximised at the 32 corners of a box;
  Bernstein coefficients in kappa; cubic symmetry reduces the 3rd variation to a few scalars + a uniform 4th-variation bound
  -> FIXED-radius local neighbourhood; convexity in the parameter extends one comparison to a half-line; Laplace-transform
  monotonicity -> unique crossing.
- Muratov-Novaga, arXiv:2610.29732 [READ pp.1-9, 11, 13-14]: BCC is the unique Coulomb (jellium) lattice minimiser. Sarnak-
  Strombergsson H_s primal/dual positive Ewald form; Prop. 5: box lower bound with per-coordinate radii
  kappa_i = H_ii - sum_j |H_ij| r_j / r_i (anisotropic Gershgorin); the FCC local box has half-width 2e-4; 46,414 boxes,
  smallest margin 5.1e-12; the checker treats the split record as untrusted input.
- Dipolar supersolids (2D droplet crystals: triangular, honeycomb, stripe): 2608.20327, 2410.15754, 2209.10450, 2308.16416
  [listing only]. All 2D or trapped; no 3D BCT. Wigner / Yukawa OCP BCC-FCC: covered by the rigorous papers above.

### (b) Verdict Q1: NOT FOUND
No m.c.c. or BCT ground state in vortex-lattice, BEC, Wigner, Yukawa or Coulomb literature. The closest structural analogue
(not prior art for the result) is the two-component BEC: an energy that is a SUM of two theta-type sums exchanged by an
involution, with the involution's fixed point (square lattice) winning on an interval bounded by Hessian sign changes.
Our m.c.c. (fixed point of L -> L*) is the 3D analogue of the square lattice there. This analogy appears not to have been noted.

## Q2. Soft matter with two length scales; Bain path; Gaussian core model

### (a) Known results
- Stillinger, Gaussian core model (1976): FCC at low density, BCC at high density [not read; known through CKS].
- Cohn-Kumar-Schurmann, "Ground states and formal duality relations in the Gaussian core model", PRE 80 (2009) 061116,
  arXiv:0911.2169 [READ in full]: 3D GCM FCC -> BCC with coexistence window 0.99899854 < rho < 1.00100312; formal duality;
  in d = 5, 6, 7 the ground states are anisotropic one-axis-rescaled D+_n(alpha), i.e. NON-symmetric lattices/periodic sets
  do win in GCM in some dimensions (not in d = 3).
- Torquato-Stillinger, PRL 100 (2008) 020602, arXiv:0710.5315 [READ]: duality theorem (energy of a lattice with potential v
  equals energy of the dual lattice with the transformed potential); self-dual potentials; CONJECTURE (see H-3).
- Cohn-Kumar, "Counterintuitive ground states in soft-core models", PRE 78 (2008) 061113, arXiv:0811.1236 [ABS]: counterexamples
  in d = 5, 7.
- Coulangeon-Schurmann, CNTP 15 (2021) 489, arXiv:1802.02072 [READ, see log]: p.2 states that in d = 3 there is a small c-interval
  where "periodic point-configurations seem not to minimize energy at all" (GCM, single Gaussian).
- Robles-Navarro et al. arXiv:2504.07338 [READ]; Cooper-Schwerdtfeger arXiv:2501.05746 [READ]; Burrows-Cooper-Schwerdtfeger
  arXiv:2107.11380 [listing]; 2502.09828, 2610.22855 (Burgers-Bain hcp<->fcc) [listing]: the Bain/cuboidal path FCC-mcc-BCC-acc for
  LJ, LJ+ATM, inverse-power; mcc named, never a minimiser. Cooper-Schwerdtfeger Thm 3.1: BCC is a critical point and local
  minimum of Epstein zeta ALONG the Bain path (1D symmetrisation argument).
- Luo-Wei, arXiv:2611.19696 [READ in part]: LJ FCC -> BCT L_X (X in (0.23, 0.307)) -> simple hexagonal. First proved BCT phase.
  Methods: tetragonal-basin uniformly convex ball ||S||_F <= 0.019 with the stationary point forced by symmetry to diag(2u,-u,-u);
  degree-12 polynomial with rational monomial bounds; Euler radial identity s^T grad F > ||S||^2/1000; Legendre support-line J
  functional; Schur / LDL^T interval tests.
- Betermin-Samaj-Travenec arXiv:2107.14020 [READ pp.1-3,5,7-11,13,15,17,19]: Riesz/LJ 3D numerics; no BCT/mcc minimiser.
- Cluster crystals / GEM-n (Likos, Mladek et al.), Lang-Likos-Watzlawek-Lowen cond-mat/0007229, Prestipino et al. cond-mat/0506012,
  Zachary-Stillinger-Torquato 0803.3974, Torquato-Zachary-Stillinger 1009.1601, two-length-scale Lifshitz-Petrich / Barkan-Diamant-
  Lifshitz (1505.07300, 1602.05361, 1907.05805, 1912.03486, 2409.11830), Rydberg-dressed 2507.16277, Jagla [listing only]:
  the two-length-scale literature produces quasicrystals, cluster and stripe phases, and A15/sigma-like phases, but I found no BCT
  with c/a = 2^{1/4}. Landau-Brazovskii / Alexander-McTague (2510.17080, 2603.03933) [listing]: Landau-level BCC preference, no mcc.
- Conway-Sloane, J. Number Theory 48 (1994) 373 [NOT READ, cited by math/0701080]: mcc is the densest and the best-covering
  ISODUAL 3D lattice. Conway-Sloane, Adv. Math. Commun. 1 (2007) 257, math/0701080 [READ in full]: mcc is also the best isodual
  quantiser; indecomposable isodual 3D lattices form an explicit 2-parameter family (alpha, beta) in (0,1)^2 (eq. 2), mcc at
  alpha = beta = 2 - sqrt2; decomposable isodual lattices form a second family (eq. 3); proof by Selling parameters + resultant.
- Berge-Martinet, J. Number Theory 32 (1989) 14 ("dual-extreme" lattices, maximise min(L) * min(L*)); Martinet JTNB 9 (1997) 169;
  Berge JTNB 12 (2000) 281 (an irrational dual-extreme form); Berge-Martinet Enseign. Math. 41 (1995) 335 (density in families,
  application to isodual lattices) [zbMATH records only, NOT READ].

### (b) Verdict Q2: PARTIAL (lattice known, phase NOT FOUND)
The lattice is known (Conway-Sloane mcc; Bain-path waypoint in chemistry/physics), and a BCT ground state is known for LJ at a
different axial ratio. A ground-state m.c.c./BCT phase for a self-dual two-scale Gaussian (or any completely monotone, or any
self-dual) potential: NOT FOUND. The new consequence H-3 (failure of the TS 2008 conjecture in d = 3 for a potential that is CM
in r^2) also NOT FOUND in the literature I searched. "Not found" is not "new": the searches are listed in raw/PHYS_*.log.

## Q3. Methods that could prove P1-P3 (ideas)

Each idea: analogy -> mechanism -> why it helps against the stiff Hessian / soft Bain mode -> cheapest first test.

I1. Separate-convexity tangent bound in (Y, Y^{-1}) [Luo-Wei Yukawa 2610.31456; Muratov-Novaga H_s].
  Mechanism: T_a(Y) = sum_k e^{-pi a Y[k]} + sum_k e^{-pi a Y^{-1}[k]} is a sum of functions convex in Y and functions convex in
  Y^{-1} (exponentials of linear forms). On a box, T_a(Y) >= T_a(Q) + <grad_Y, Y-Q> + <grad_{Y^{-1}}, Y^{-1}-Q^{-1}>, and Y^{-1}
  is itself coordinatewise convex/concave in Iwasawa coordinates, so the bound is a minimum over 32 corners. No Taylor
  remainder, no tail bound beyond the exponential. Why it helps: the F10 box bound loses a factor tied to the Hessian condition
  number; a first-order convexity bound is exact at the box centre and its error is second order in the box width only through
  the convexity GAP, which is small in the soft (Bain) direction because the soft direction is soft in both halves. Cheap test:
  re-run the F10 a=16 root box using this bound in place of the current one, Python + mpmath interval, on the 3.372e-4 open
  region only; success = the open volume shrinks by >10x.

I2. Symmetry-forced convex basin of fixed radius [Luo-Wei LJ tetragonal basin 2611.19696; Luo-Wei Yukawa 3rd/4th variation].
  Mechanism: use Aut(mcc) (order 16, Conway-Sloane) and the involution L -> L* to reduce the 3rd-order tensor at mcc to a few
  scalars; bound the 4th variation uniformly on a ball; show the ball ||S|| <= r0 (r0 fixed, e.g. 1e-2 after whitening) is
  uniformly convex, then the Euler radial identity s^T grad T > c ||s||^2 on the ball shell. Why it helps: replaces the 1e-5
  certified region (F10) by a fixed-radius one, which is what the branch and bound needs to terminate. Soft mode: work in the
  whitened coordinates H^{-1/2} s, so "radius" is measured in energy units, and treat the Bain direction by the 1D argument (I3).
  Cheap test: compute exactly the cubic and quartic Taylor coefficients of T_a at mcc in the E1..E5 basis at a=12,16 and the
  radius r0 where the quadratic dominates; check that r0 >> 1e-5.

I3. One-dimensional Bain-path proof with the involution [two-component BEC: Luo-Wei-Zou 2110.08728; Cooper-Schwerdtfeger Thm 3.1].
  Mechanism: on BCT(A, C) at fixed covolume, the involution L -> L* maps the family to itself (BCT(A,C)* = M.BCT(2/A,4/C)), so
  T_a restricted to the family is symmetric about mcc, exactly as the BEC energy is symmetric about the square lattice. Write
  the restricted energy as X e^{-pi a y} + Y e^{-pi a / y}-type sums and apply AM-GM / Montgomery-operator monotonicity to get
  "T_a decreases towards mcc along the Bain path" for a >= a_h. Why it helps: the Bain mode is the soft direction; proving
  monotonicity along it analytically removes it from the numerical search, leaving a 4-dimensional, uniformly stiff problem.
  Cheap test: numerically check sign(d/dA T_a(BCT(A))) on A in [1/2, 1] for a in {10.7, 12, 16, 30} and the Montgomery-type
  operator sign on the theta factors t3, t2; one afternoon in mpmath.

I4. Palais symmetric criticality + the isodual 2-parameter family [Conway-Sloane math/0701080 eq. (2)].
  Mechanism: L -> L* is an isometry of SL(3)/SO(3) (Y -> Y^{-1}, up to the Weyl element), and T_a is invariant under it. The
  fixed set is the isodual locus, explicitly parametrised by (alpha, beta) (plus the decomposable family). The Hessian at mcc
  splits into an invariant block (tangent to the isodual locus) and an anti-invariant block. Global strategy: (i) on the 2-D
  isodual family, minimise T_a by Conway-Sloane style elimination (rational in theta values) or a 2D Arb grid; (ii) off the
  locus, use T_a(L) - T_a(iso(L)) >= 0 where iso(L) is a geodesic midpoint of L and L*, using geodesic convexity of each theta
  term along that geodesic (e^{-pi a Y[k]} is log-convex along Y = Q^{1/2} e^{tX} Q^{1/2}). Why it helps: reduces P1 to a 2D
  problem plus a convexity statement, and the anti-invariant directions are exactly where the primal and dual halves pull in
  opposite directions (a convexity-friendly structure). Cheap test: check numerically that for random L the midpoint M of the
  geodesic L -> L* has T_a(M) <= T_a(L) (a=12, 16; 10^4 samples). If true, P1 reduces to isodual lattices.

I5. Large-a limit: dual-extreme / isodual geometry of numbers [Berge-Martinet 1989; Conway-Sloane 1994; Martinet 1997].
  Mechanism: as a -> infinity, T_a ~ N1 e^{-pi a lambda(L)^2} + N1* e^{-pi a lambda(L*)^2}, so the minimiser must maximise
  min(lambda(L), lambda(L*)) (then the kissing numbers). For isodual lattices this is the densest isodual problem solved by
  Conway-Sloane (mcc). Need: max over ALL lattices of min(lambda, lambda*) is attained at mcc. Note lambda*lambda* is the
  Berge-Martinet invariant whose maximum in d = 3 is 3/2 at FCC/BCC (both), while mcc has lambda = lambda* = 1.207 > FCC's
  min = 1.19. Why it helps: gives P1 for a >= a_0 with an explicit a_0 by perturbation (the soft mode becomes irrelevant at large
  a since the problem localises at the max-min point), and gives the endpoint of P3. Cheap test: check whether max min(lambda,
  lambda*) over 3D lattices is in the Berge-Martinet literature (I could only see zbMATH records, not texts); else prove it with
  a Selling-parameter (Voronoi reduction) case analysis, 2 days.

I6. Anisotropic Gershgorin / whitened boxes [Muratov-Novaga Prop. 5].
  Mechanism: box radii r_i chosen per eigen-direction with kappa_i = H_ii - sum_j |H_ij| r_j / r_i > 0; long boxes along the
  Bain direction, short along stiff ones. Why it helps: the F10 isotropic boxes are limited by the soft direction; aspect
  ratio sqrt(lambda_max / lambda_min) buys that factor per box. Cheap test: compute the Hessian at mcc for a = 16, pick r_i ~
  1/sqrt(lambda_i), and report the largest certified box volume vs the current one.

I7. Concavity in the parameter for a_c uniqueness and the phase diagram P2 [Luo-Wei Mueller-Ho proof 2610.12203;
  Luo-Wei Yukawa Laplace monotonicity].
  Mechanism: a -> min_L E_a(L) is an infimum of functions of a; with the right normalisation (e.g. in the variable s = log a, or
  after dividing by the leading exponential) each branch is convex/concave, so FCC vs mcc can cross only once; for the
  difference E_FCC - E_mcc write it as a Laplace transform of a signed measure on squared norms and use Descartes' rule of signs
  for exponential sums (number of sign changes of the shell-count difference bounds the number of crossings). Why it helps:
  turns "a_c is unique and the phase diagram has these regions" into a finite check on shell data. Cheap test: compute the
  shell-count difference sequence for FCC vs mcc and FCC vs BCC (both primal and dual shells, weighted by a^{-3/2} correctly)
  and count sign changes.

I8. Torquato-Stillinger counterexample as a free corollary (H-3) and Maxwell construction for P2.
  Mechanism: the full ground-state problem (not just lattices) at density 1 has, by TS duality, the same structure; mcc beating
  the FCC/BCC convex hull at a > a_c falsifies the conjecture for d = 3. Cheap test: done at Tier X (ts_conjecture_check.out);
  next: Arb interval version + the analytic bound on the hull gain (strict convexity of 1/v). Also check against periodic
  non-lattice competitors (two-point bases: hcp, D+_3-type) before any claim beyond "among lattices and lattice coexistence".

I9. SDP / bootstrap and Cohn-Elkies style lower bound for P3 [Bertucci-Bonifacio 2606.13771 READ; Cohn-Kumar-Schurmann].
  Mechanism: Phi_3 is a minimax over scales; a lower bound needs a certificate valid for ALL lattices: positive-definite
  combinations of theta values at several scales (modular constraints of theta_L and theta_{L*} are linked by Poisson) solved
  as an SDP. Why it helps: gives a non-perturbative lower bound that does not see the Hessian at all. Caveat: these bounds are
  sharp only in d = 2, 4, 8, 24; in d = 3 they are not expected to be sharp (B-B upper bound 1.3381 vs 4/3). Cheap test: LP with
  a handful of Gaussian test functions for a two-scale version, see how far below 6.845e-4 it lands.

## Q4. Diamond lattice, rock-salt (charged) structures, soft-matter diamond-forming potentials

Started 2026-12-17, requested by Xav ("diamant, sel et matière molle"). Scope: (i) is there a rigorous ground-state
optimality proof for the diamond lattice/network, analogous to the FCC/BCC proofs in H-2; (ii) is there one for the
rock-salt (two-charge alternating cubic) structure, which F18 PREREG explicitly puts out of scope for 3D; (iii) what
does the soft-matter literature say about potentials that favour a diamond or rock-salt ground state, as a possible
bridge between F18's charged periodic sets (1D/2D, out-of-scope 3D) and the m.c.c./BCT programme (P1-P3). Searches:
`raw/Q4_zb.log`, `raw/Q4_ax.log` (zbMATH Open API + arXiv export API, `tools/search.py`); full texts via alphaXiv MCP.

### (a) Rock-salt / charged lattices: PROVEN (Born's conjecture)
- Bétermin-Knüpfer, "On Born's conjecture about optimal distribution of charges for an infinite ionic crystal",
  arXiv:1704.02887 [READ: abstract, intro, Thm/Cor statements] — **proves Born's 1921 conjecture**: among periodic
  ±1 charge distributions on a FIXED d-dimensional orthorhombic (in particular cubic) lattice, the rock-salt
  alternation is the energy minimiser, for a class of completely monotone interaction potentials that includes
  Coulomb for d ≥ 3; also proves optimality of a two-component honeycomb charge distribution on the 2D triangular
  lattice. Method: reduces the charge-optimisation problem to a minimisation of a *translated* lattice theta
  function (direct structural analogue of the theta-function tools already used in the F9/F10 m.c.c. programme
  and in F18's Dirichlet-series/Euler-product machinery).
- Bétermin-Faulhuber-Knüpfer, "On the optimality of the rock-salt structure among lattices with charge
  distributions", arXiv:2004.04553 [READ: abstract, intro, theorem statements (2.1-2.7), Conjecture 2.7] — extends
  (a) to let the LATTICE SHAPE also vary (not just the charge pattern on a fixed lattice): proves the d-dimensional
  rock-salt structure (cubic lattice, alternating ±1 charges) is always a *critical point* among periodic
  charge/lattice structures of fixed density, for a large class of potentials (Thm 2.1); proves high-density
  minimality and low-density non-optimality for inverse-power-law and Gaussian potentials among orthorhombic
  lattices (Thms 2.2-2.6); states as **Conjecture 2.7** (open) that rock-salt is the GLOBAL minimiser among *all*
  lattices and periodic charges (not just orthorhombic), supported numerically in d = 2, 3, 8; in d = 2 they find a
  phase transition "triangular → rhombic → square → rectangular" in the minimiser's shape as density decreases —
  structurally the direct 2-charge analogue of the Bain/cuboidal path (FCC-mcc-BCC) already in H-1/H-3/I3.
- These two papers jointly answer the "salt" half of the request: optimality of rock-salt on a fixed lattice is a
  THEOREM (Born's conjecture, proved 2018); optimality of rock-salt over ALL lattices is a stated open CONJECTURE
  (2020), not yet proved even at a single density, and apparently never numerically contradicted.

### (b) Diamond lattice: NOT a proven ground state of any natural pair potential
- No analogue of Born's theorem was found for the diamond lattice. Targeted queries (`Q4_zb`, `Q4_ax`:
  "diamond lattice ground state", "diamond cubic periodic minimize", zbMATH "diamond lattice optimality") return
  no rigorous optimality proof for the diamond network under a radially symmetric pair potential; the only proved
  3D non-FCC/BCC lattice ground state found anywhere in this review (H-2, Luo-Wei LJ, arXiv:2611.19696) is BCT, not
  diamond.
- Jain-Errington-Truskett, arXiv:1309.1132 [READ in full] (companion: Jain-Errington-Truskett, Soft Matter 9, 3866
  (2013), not on arXiv, ABS only via citation) — **soft matter**, not a proof: an *inverse-designed* isotropic,
  convex, short-range repulsive pair potential φ_dia, obtained by numerical optimisation (not derived from a
  physical model), has diamond as its T = 0 ground state over "a wide range of densities" (claimed, not proved for
  all densities — a finite candidate-lattice comparison at T=0, then free-energy MC at T>0). At finite T the
  diamond phase survives as a stable region of the phase diagram alongside FCC, BCC, hexagonal, A7, A20, βSn. A
  companion potential φ_sc favours simple cubic instead; the two potentials differ only "subtly" (shoulder height),
  which the authors note is itself worth explaining. Marcotte-Stillinger-Torquato (cited as refs. 28-29, 35 in
  1309.1132; NOT read, MEM-level only via citation) independently found a similar diamond-forming potential by a
  different inverse-design method ⇒ the qualitative shape of "a diamond-favouring potential" is robust across
  methods, but in every case the potential is FOUND BY SEARCH, not derived, and the optimality is checked against a
  finite candidate list, not proved.
- Grason-Thomas, "How does your gyroid grow?: A mesoatomic perspective on supramolecular, soft matter network
  crystals", arXiv:2212.00938 [ABS/listing only] and related triply-periodic-minimal-surface hits (Hao Chen
  2608.02120, 1610.07926; Duque et al. 2309.04632) [ABS/listing]: diamond (and gyroid) networks appear throughout
  self-assembling soft matter (block copolymers, DNA/protein assemblies) as triply-periodic *minimal-surface*
  network phases, a different (continuum, surface-energy) optimality criterion from the discrete pair-potential
  lattice-energy criterion used everywhere else in this review (F9/F10/F18); not cross-checked against the
  discrete criterion and NOT used as evidence for anything here.

### (c) Verdict Q4
- **Rock-salt / salt**: fixed-lattice optimality is a theorem (Bétermin-Knüpfer 2018, Born's conjecture); all-lattice
  optimality is an explicit, numerically-supported open conjecture (Bétermin-Faulhuber-Knüpfer 2020, Conjecture
  2.7), not contradicted by anything found here. This is the strongest, most citable prior-art result among the
  three topics, and it directly abuts F18's own stated scope boundary (F18 PREREG §0: "3D (diamond, hcp…) … out of
  scope, each needs its own preregistration" — rock-salt in 3D is the charged/2-colour case of exactly that
  boundary, 1D/2D versions of which F18 E1-E4 already test).
- **Diamond**: NOT FOUND as a proven ground state of any completely-monotone or other "natural" (non-inverse-
  designed) pair potential, in 3D or otherwise; it appears only as (i) a numerically inverse-designed soft-matter
  target (Jain-Errington-Truskett and others; empirical, finite-candidate-list optimality, not a proof) and (ii) a
  continuum minimal-surface network phase (different optimality notion, not reconciled with the lattice-energy
  one). No contradiction of anything in the repository was found; this is a genuine gap, not a new result.
- **Soft matter** (as a general topic, beyond Q2's GCM/cluster-crystal coverage): the diamond/simple-cubic inverse-
  design literature (b) is the main new thread; it does not touch P1-P3 (BCT/mcc) directly, but it is a second,
  independent illustration — alongside the Bain-path soft matter already in Q2 — that THREE-dimensional,
  low-symmetry (non-FCC/BCC/cubic) lattice and network ground states do occur for engineered isotropic potentials,
  reinforcing that an mcc/BCT ground state for a *natural* (not inverse-designed) potential, as in F9/F10, would
  still be the first instance among potentials not specifically built to produce it.
- Nothing here changes any tier in this repository; Q4 is Tier X (own synthesis of READ/ABS sources), same honesty
  rules as Q1-Q3 apply (see Honesty notes below).

### (d) Possible next steps (not started; no PREREG written, no compute run)
- A genuine extension would be: F18-style, exact/finite tests of Conjecture 2.7 (rock-salt among ALL 3D lattices,
  not just orthorhombic) restricted to a finite, preregistered family (e.g. the Bravais lattices already enumerated
  for F9/F10, or a rational/CM-potential slice), independent of Bétermin-Faulhuber-Knüpfer's own numerics — this
  reuses F18's Euler-product/charge-function machinery (E1-E4) directly, just in 3D and with charges instead of a
  0/1 indicator.
- Diamond has no analogous theorem to try to reproduce; any F-series work here would be exploratory (does OUR
  m.c.c./BCT energy T_a, or F18's Euler-product energy, ever prefer a diamond-type periodic set for some parameter
  range?), not a verification of a known result, and would need its own hypotheses and success criteria before any
  run, per the project's preregistration rule.
- Per Xav's instruction this session: write up this literature section tonight; a PREREG for either extension is
  separate work, to be drafted next and shown to Xav before any computation (no tier claimed, nothing run).

## Q5. Non-crystals: quasicrystals and other aperiodic ground states

Started 2026-12-18, requested by Xav ("les non-cristaux"), continuing directly from F18 PREREG's third listed
out-of-scope item ("quasicrystals... each needs its own preregistration", PREREG §0) and from Q4's diamond/
rock-salt pattern. Question: is there any potential — physical or soft-matter, proved or merely numerical — whose
TRUE (T = 0) ground state is a quasicrystal or other aperiodic configuration, as opposed to a periodic one that
merely resembles one (an "approximant")? Searches: `raw/Q5_zb.log`, `raw/Q5_ax.log`; full texts via alphaXiv MCP.

### (a) Rigorous mathematics: a proved 1D aperiodic ground state EXISTS, but as an instability result
- Hamrick-Radin, "The symmetry of ground states under perturbation", J. Stat. Phys. 21 (1979) 601-607 [cited via
  Blanc-Lewin arXiv:1504.01153 §2.3, ref. [124]; NOT read directly, MEM-level citation only] — construct an
  explicit 1D pair potential (an arbitrarily small, highly oscillating perturbation of a potential whose own ground
  state IS periodic/equidistant, à la Ventevogel-Nijboer) whose ground state has NO periodicity at all. Blanc-Lewin
  state the moral explicitly: "crystallization is an unstable property if V is perturbed by a small but highly
  oscillating function" (§2.3) — i.e. the known 1D aperiodic ground state is a genuine theorem, but it is also a
  demonstration of FRAGILITY, not of a robust or natural mechanism, and it is 1D only. Blanc-Lewin cite no analogous
  d ≥ 2 result anywhere in their survey (their only other quasicrystal-related citation is Radin, "Crystals and
  quasicrystals: a continuum model", Comm. Math. Phys. 105 (1986) 385-390 [cited, NOT read], listed but not
  discussed in the body text we read). This is the strongest rigorous result found on this topic, and it already
  tempers any hope of a "natural" aperiodic ground state in higher dimensions.
- No d ≥ 2 or d = 3 analogue — a potential proved (not merely simulated) to have a quasicrystalline or other
  aperiodic T = 0 ground state — was found anywhere in this review, in Blanc-Lewin's own extensive 2015 survey of
  the crystallization conjecture or in the targeted searches below.

### (b) Soft matter / molecular dynamics: quasicrystals are consistently ENTROPY-stabilized, not T=0 ground states
- Barkan-Diamant-Lifshitz, arXiv:1005.5257 [READ in full] — explains the stability of DODECAGONAL soft-matter
  quasicrystals via a mean-field coarse-grained free energy: two characteristic length scales in the Fourier
  transform of the pair potential (ratio ≈ 2cos(π/12)) PLUS effective three-body terms from translational entropy
  (the Lifshitz-Petrich mechanism, already cross-referenced from Q2). The stabilization is explicitly a FINITE-
  TEMPERATURE, free-energy (entropy-included) result: "the delicate interplay between interaction and entropy can
  give rise to stable quasicrystals" — not a T = 0 energy minimisation. Octagonal and decagonal symmetries are
  stated (citing Lifshitz-Petrich 1997) to be UNREACHABLE by this mechanism at all, "due to insufficiently-many
  resonant triplets of modes": a genuine structural obstruction for 12-fold order specifically, within this model.
- Engel-Trebin, arXiv:0709.4399 [READ in full] — a concrete, simulated Lennard-Jones-Gauss (two-length-scale)
  model that DOES form a decagonal quasicrystal above a critical temperature T_c. Crucially, the paper's own stated
  conclusion is the opposite of a quasicrystal ground state: "the decagonal phase is stabilized by the entropy of
  phason fluctuations... the quasicrystal cannot be stable at T = 0" (their final section), demonstrated directly —
  the periodic approximant "Xi" has strictly lower potential energy (E = -6.70 vs -6.66 for the quasicrystal) over
  a grid of 2601 competing periodic approximants, and one of the two phason elastic constants at the quasicrystal's
  saddle point is NEGATIVE (λ₂ = -2.1), which is itself the mechanism of the T=0 instability. This is a rare case
  where a paper explicitly tests and REJECTS "quasicrystal is the ground state" for its own model, in its own
  words — the cleanest negative result found anywhere in this review (Q1-Q5).
- Haji-Akbari et al., arXiv:1012.5138 (Nature 2010, cited via zbMATH) [ABS only] and Damasceno-Glotzer-Engel,
  arXiv:1702.08678 [ABS only]: hard-tetrahedra and other hard/soft-particle simulations finding quasicrystalline
  or quasicrystal-APPROXIMANT phases; in all cases these are finite-T simulation results (densely packed /
  self-assembled), not T=0 ground-state proofs, and not read in enough depth here to say more.
- The broader phase-field-crystal / Lifshitz-Petrich numerical literature (Jiang-Zhang and collaborators,
  arXiv:1505.07300, 1903.07859, 1602.05361, 1912.03486, and others found in `raw/Q5_ax.log`) studies STABILITY
  (free-energy local minima, phase diagrams) of quasicrystal-forming free energies, never a T = 0 global
  optimality proof; none read beyond title/abstract here.

### (c) Verdict Q5
- **A rigorous, non-fragile, natural (not adversarially constructed) potential with a quasicrystalline or other
  aperiodic T = 0 GLOBAL ground state: NOT FOUND**, in mathematics or in physics/soft matter, in anything read or
  listed in this review. The one existing mathematical proof of an aperiodic ground state (Hamrick-Radin 1979) is
  explicitly a 1D instability/perturbation construction, not a natural mechanism, and has no known higher-
  dimensional analogue even as a citation in a 2015 survey devoted to exactly this question.
  **Every physics/soft-matter quasicrystal result read in detail explicitly attributes stability to ENTROPY at
  T > 0**, and in the one case with an explicit T = 0 energy comparison (Engel-Trebin), the quasicrystal LOSES to a
  periodic approximant and is shown unstable at T = 0 by its own phason elastic constants.
- This sharpens, rather than just extends, the Q2/Q4 "NOT FOUND" pattern (H-2, Q2(b), Q4(c) for diamond): for
  diamond and mcc/BCT the question is open (no proof either way for a natural potential); for quasicrystals, the
  one detailed case checked (Engel-Trebin) is a stated NEGATIVE result at T = 0, and the general soft-matter
  mechanism (Lifshitz-Petrich / Barkan-Diamant-Lifshitz) is BY CONSTRUCTION an entropic, T > 0 phenomenon, not a
  T = 0 energy statement at all — so there is no candidate mechanism here analogous to F9/F10's m.c.c./BCT (a true
  T = 0 energy minimiser for a specific potential), only finite-temperature stabilisation.
- Nothing here changes any tier in this repository. Tier X (own synthesis of READ/ABS/MEM sources), same honesty
  rules as Q1-Q4.

### (d) Possible next steps (not started; no PREREG written, no compute run)
- The cleanest, most F-series-shaped question raised by (a)/(b) is NOT "does a quasicrystal ever win at T=0" (every
  detailed case found says no, or is fragile/1D) but the T=0 side of F9/F10's own programme: is m.c.c./BCT's win
  over FCC/BCC for f_a (a > a_c) itself fragile in the Hamrick-Radin sense (destroyed by an arbitrarily small
  oscillating perturbation of f_a), or robust? This is answerable with the EXISTING F9/F10 Hessian/perturbation
  machinery, reusing P1-P3's own tools, and is a genuinely new question this review raises — not started, no
  PREREG. A draft (not frozen, not run) is at `experiments/F20_mcc_robustness/PREREG.md`.
- A second possible thread: Engel-Trebin's phason-elastic-constant argument (λ₂ < 0 ⇒ T=0 instability) is a
  reusable DIAGNOSTIC, not specific to their potential; checking whether an analogous "quasicrystal-vs-approximant"
  comparison can even be POSED for F18's Euler-product/charge machinery (which has no phason degree of freedom, no
  geometric tiling structure) is unclear and would need its own scoping before any PREREG.
- Per Xav's instruction this session: literature only, nothing run; any next step needs its own PREREG and his
  sign-off, same rule as Q4.

## Q6. Robustness of the m.c.c. win; further leads (2026-12-18, Xav: "améliore et cherche d'autres pistes")

Searches: `raw/Q6_zb.log`, `raw/Q6_ax.log`. Full text via alphaXiv MCP.

### (a) The right framework already exists: signed superpositions of Gaussians (Bétermin-Petrache)
- Bétermin-Petrache, "Optimal and non-optimal lattices for non-completely monotone interaction potentials",
  Anal. Math. Phys. 9 (2019) 2033-2073, arXiv:1806.02233 [READ: abstract, Thm 1.5, Question 1.6]. They write
  f(r²) = ∫ e^{-t r²} dμ_f(t) (μ_f = inverse Laplace transform, a signed Radon measure) and give minimality /
  non-minimality criteria from the SIGN of μ_f near 0 and near +∞ (Thm 1.5: if μ_f < 0 on (0, r0), resp. on
  (r0, ∞), the universal minimiser L_m of the theta functions loses at large, resp. small, scale). Their
  **Question 1.6** asks: "how negative can μ_f be while the triangular lattice stays the minimiser at all scales?"
- Consequence for us: the perturbed potentials of F20 (f_a + δ Σ c_k e^{-π b_k r²}) have an ATOMIC μ, so the
  energy is EXACTLY Σ (weights) × θ_L(scales) — computable with `F9_frontier/H2/arbtheta.py` by linearity, no
  Fourier transform of an arbitrary g needed. F20 is a quantitative 3D instance of Bétermin-Petrache Question 1.6,
  with the difference that in 3D there is no universal minimiser (FCC wins θ_L(t) at large t, BCC at small t), so
  the m.c.c. win is itself a "frustration" between scales held together by the self-dual weighting.
- The rest of Bétermin's line [listing only, `raw/Q6_ax.log`]: "Minimal soft lattice theta functions" 1809.00473;
  "2D theta functions and crystallization among Bravais lattices" 1502.03839; "Optimal lattice configurations for
  interacting spatially extended particles" (Bétermin-Knüpfer) 1710.05581 — the last one (smeared particles =
  convolving f with a Gaussian) is a second natural perturbation family for F20, again Gaussian-closed.

### (b) First quantitative observation (Tier X arithmetic on EXISTING numbers, no new run)
Using D(b) = T_b(FCC) − T_b(mcc) already printed by `F9_frontier/H2/it02_output.txt` (committed, Arb mid-points) and
the identity f_{1/b} = b^{3/2} f_b (so D(1/b) = b^{3/2} D(b)): for the self-dual perturbation f_a + δ f_b (which
keeps m.c.c. a critical point, since it keeps the L ↦ L* symmetry), the m.c.c.-vs-FCC margin is D(a) + δ D(b), so
FCC/BCC win back as soon as δ > δ*(a, b) = D(a) / (−D(b)) for 1/a_c < b < a_c. Values:

| a \ b | 1 | 2 | 3 | 4 | 6 | 8 | 10 | 10.7 |
|---|---|---|---|---|---|---|---|---|
| 12 | 1.3e-17 | 1.2e-16 | 2.6e-15 | 7.4e-14 | 9.4e-11 | 2.0e-7 | 1.1e-3 | 0.23 |
| 13 | 5.6e-19 | 5.2e-18 | 1.2e-16 | 3.3e-15 | 4.2e-12 | 8.9e-9 | 4.7e-5 | 1.0e-2 |

Reading: in sup norm the global m.c.c. win is extremely fragile (adding 1.3e-17 · f_1 to f_12 gives the win back to
FCC/BCC), but the mechanism is NOT the Hamrick-Radin one (oscillation); it is a SCALE mismatch: every
lattice-dependent quantity of f_a is O(e^{-π a λ²}) ≈ 1e-20 at a = 12, while a broader Gaussian has lattice-dependent
part O(1e-3). Relative to its own scale the win is not knife-edge (D/(T(FCC)−2) = 3.4% at a = 12, same file).
So "robust or fragile" has no meaning until the norm is fixed; F20's draft hypothesis H1 (frequency matters) is
probably the wrong variable — the operative variable is the perturbation's scale b. F20 is revised accordingly.
Also: for δ > 0 the perturbed potential stays completely monotone in r², so the H-3 Torquato-Stillinger
counterexample survives exactly on 0 ≤ δ < δ*(a, b): it is an open set, but very thin along broad directions.

### (c) Other leads found or sharpened (not started; each needs its own PREREG)
- L1 (phase diagram of the two-scale self-dual family). T_{a,b,δ} = T_a + δ T_b is a 3-parameter family of
  self-dual CM energies containing F9-H2 as δ = 0. Map where m.c.c. is (i) the global lattice winner,
  (ii) only a local minimum (metastable: global flip before local loss, which (b) suggests happens first since the
  global margin is 3% of scale while the Hessian entries are O(1) of scale — to be checked), (iii) a saddle.
  Exactly computable: δ* from D, local threshold from the diagonal Hessians (Lemma H holds for every radial
  self-dual energy). This is the cleanest F20 round 1.
- L2 (Bétermin-Knüpfer smeared particles, 1710.05581). Convolving f_a with a Gaussian of width ε maps f_a to
  another two-Gaussian potential with shifted scales and weights; asks whether "spatially extended" particles keep
  the m.c.c. phase. Gaussian-closed, same tools.
- L3 (Engel-Trebin diagnostic, Q5(b)). Their T = 0 test (energy vs phason strain over 2601 approximants) is
  a template for an honest "does any periodic non-lattice set beat m.c.c." check — H-3/I8 already list two-point
  bases (hcp, D3+ type) as the missing competitors. F18's exact pair-zeta machinery computes such energies.
- L4 (Bétermin-Petrache Thm 1.5 as a proof tool for P2). The sign pattern of μ for the self-dual f_a is two atoms
  (scales a and 1/a, both positive); whether Thm 1.5's large/small-scale argument can be adapted to a two-atom
  measure with NO universal minimiser (3D) is unchecked — a possible proof route for P2, complementary to I7.

## Ranked top 3 (for P1 first, then P2/P3)

1. I1 + I6 (separate-convexity tangent bound in Y and Y^{-1}, with whitened anisotropic boxes). Most direct: the energy is
   literally the primal + dual convex-kernel form the 2026 Yukawa/Coulomb proofs were built for; drop-in replacement for the
   F10 bound; testable on the existing open region within a day.
2. I3 + I4 (Bain-path monotonicity via the involution, then Palais reduction to the 2-parameter isodual family of
   Conway-Sloane). Removes the soft mode analytically and cuts dimension 5 -> 2 + a convexity statement; the two-component BEC
   proofs are the template; the midpoint test is cheap and decisive.
3. I2 (symmetry-forced fixed-radius convex basin, Luo-Wei LJ/Yukawa style) as the local end-game, with I5 for large a.
   Converts the 1e-5 certified neighbourhood into a fixed radius uniformly in a, which is what makes the branch and bound
   terminate.
Side result worth stating carefully: H-3 (TS 2008 conjecture fails in d = 3), Tier X, needs Arb + non-lattice competitors.

## Honesty notes
- READ means pages queried through the alphaXiv PDF tool (page lists in the log); ABS = abstract or listing; zbMATH-only items
  are marked. Conway-Sloane 1994 and Berge-Martinet were NOT read; their content is as cited by papers I did read.
- The F9/F10 statements (a_c, a_h, a_s, 1e-5, 3.372e-4) are from the repository files, not re-derived here.
- The Tier X check is my own script (physics_checks/ts_conjecture_check.py), lattice competitors only, grid hull, 90 digits.
- Search logs: raw/PHYS_alphaxiv.log, raw/PHYS_Q1_ax.log, raw/PHYS_Q2_ax.log, raw/PHYS_Q3_zb.log, raw/PHYS_Q1_zb.log, raw/json/.
